from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from .forms import RegisterForm, ProfileForm
from django.db.models import Q
from .models import Profile, BookSwipe, ChatMessage, Friendship, get_friendship_status, Report, UserBlock, Punishment
from books.models import Book
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
import random
from django.contrib import messages
from django.http import JsonResponse
import json
from django.utils import timezone
from django.db.models import Q

from datetime import timedelta
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect('profile')


    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    if request.user.is_superuser:
        return redirect('admin_reports')
    profile, created = Profile.objects.get_or_create(user=request.user)
    recent_books = Book.objects.filter(added_by=request.user).order_by('-created_at')[:3]
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    context = {
        'form': form,
        'recent_books': recent_books
    }
    return render(request, 'users/profile.html', context)

@login_required
def user_books(request):
    user_books_query = Book.objects.filter(added_by=request.user)

    author_filter = request.GET.get('author', '')
    year_filter = request.GET.get('publication_year', '')
    genre_filter = request.GET.get('genre', '')

    sort_by = request.GET.get('sort_by', 'date_desc')

    if author_filter:
        user_books_query = user_books_query.filter(author__icontains=author_filter)

    if year_filter:
        try:
            user_books_query = user_books_query.filter(publication_year=int(year_filter))
        except (ValueError, TypeError):
            pass

    if genre_filter:
        user_books_query = user_books_query.filter(genre=genre_filter)

    if sort_by == 'title_asc':
        user_books_query = user_books_query.order_by('title')
    elif sort_by == 'year_desc':
        user_books_query = user_books_query.order_by('-publication_year')
    else:
        user_books_query = user_books_query.order_by('-created_at')
    books_count = user_books_query.count()
    current_filters = {
        'author': author_filter,
        'publication_year': year_filter,
        'genre': genre_filter
    }
    context = {
        'user_books': user_books_query,
        'books_count': books_count,
        'genre_choices': Book.GENRE_CHOICES,
        'filters': current_filters,
        'current_sort': sort_by
    }
    return render(request, 'users/user_books.html', context)

@login_required
def tinder(request):
    swiped_book_ids = BookSwipe.objects.filter(user=request.user).values_list('book_id', flat=True)
    potential_books = Book.objects.exclude(id__in=swiped_book_ids).exclude(added_by=request.user)
    if not potential_books.exists():
        context = {
            'book': None,
            'no_books': True
        }
        return render(request, 'users/tinder.html', context)
    random_book = potential_books.order_by('?').first()
    context = {
        'book': random_book,
        'no_books': False
    }
    return render(request, 'users/tinder.html', context)

def _is_match(user_a, user_b):
    liked_by_a = BookSwipe.objects.filter(
        user=user_a,
        swipe_type='like',
        book_owner=user_b
    ).exists()

    liked_by_b = BookSwipe.objects.filter(
        user=user_b,
        swipe_type='like',
        book_owner=user_a
    ).exists()

    return liked_by_a and liked_by_b

@login_required
def swipe_book(request, book_id):
    if request.method != 'POST':
        return redirect('tinder')
    book = get_object_or_404(Book, id=book_id)
    swipe_type = request.POST.get('swipe_type')
    existing_swipe = BookSwipe.objects.filter(user=request.user, book=book).first()
    if existing_swipe:
        return redirect('tinder')

    BookSwipe.objects.create(
        user=request.user,
        book=book,
        book_owner=book.added_by,
        swipe_type=swipe_type
    )

    if swipe_type == 'like':
        user_a = request.user
        user_b = book.added_by

        if _is_match(user_a, user_b):
            return redirect('match', user_b.id)
    return redirect('tinder')
def _get_matching_books(user_a, user_b):
    a_liked = BookSwipe.objects.filter(
        user=user_a,
        swipe_type='like',
        book_owner=user_b
    ).values_list('book', flat=True)

    b_liked = BookSwipe.objects.filter(
        user=user_b,
        swipe_type='like',
        book_owner=user_a
    ).values_list('book', flat=True)

    return (
        Book.objects.filter(id__in=a_liked),
        Book.objects.filter(id__in=b_liked)
    )

@login_required
def match_info(request, user_id):
    other = get_object_or_404(User, id=user_id)

    if not _is_match(request.user, other):
        return redirect('tinder')

    you_liked, other_liked = _get_matching_books(request.user, other)

    friend_status, friend_request_id = get_friend_data(request.user, other)

    return render(
        request,
        'users/match_info.html',
        {
            'other': other,
            'you_liked': you_liked,
            'other_liked': other_liked,
            'friend_status': friend_status,
            'friend_request_id': friend_request_id
        }
    )

def get_friend_data(request_user, other_user):
    status = get_friendship_status(request_user, other_user)

    if status == "received":
        fr = Friendship.objects.filter(
            from_user=other_user,
            to_user=request_user
        ).first()
        req_id = fr.id
    else:
        req_id = None

    return status, req_id

def all_matches(request):
    users_i_liked = BookSwipe.objects.filter(
        user=request.user,
        swipe_type='like'
    ).values_list('book_owner', flat=True).distinct()

    matches = []

    for other_user_id in users_i_liked:

        if BookSwipe.objects.filter(
                user_id=other_user_id,
                book_owner=request.user,
                swipe_type='like'
        ).exists():

            other_user = User.objects.get(id=other_user_id)

            books_i_liked = BookSwipe.objects.filter(
                user=request.user,
                book_owner=other_user,
                swipe_type='like'
            ).select_related('book')

            books_they_liked = BookSwipe.objects.filter(
                user=other_user,
                book_owner=request.user,
                swipe_type='like'
            ).select_related('book')

            # Build match dict
            match = {
                'user': other_user,
                'books_i_liked': [swipe.book for swipe in books_i_liked],
                'books_they_liked': [swipe.book for swipe in books_they_liked],
                'total_books': books_i_liked.count() + books_they_liked.count(),
            }

            status = get_friendship_status(request.user, other_user)
            match['friend_status'] = status

            if status == "received":
                fr = Friendship.objects.filter(
                    from_user=other_user,
                    to_user=request.user
                ).first()
                match['friend_request_id'] = fr.id
            else:
                match['friend_request_id'] = None
            # --- END ---

            matches.append(match)

    context = {
        'matches': matches,
        'total_matches': len(matches)
    }

    return render(request, 'users/all_matches.html', context)


@login_required
def user_profile(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user == request.user:
        return redirect('profile')
    active_punishment = None
    if request.user.is_staff:
        active_punishment = Punishment.objects.filter(
            user=user,
            is_active=True,
            end_date__gt=timezone.now()
        ).first()
    if request.method == 'POST' and 'report_reason' in request.POST:
        reason = request.POST.get('report_reason', '').strip()
        if not reason:
            messages.error(request, 'Podaj powód zgłoszenia.')
            return redirect(request.META.get('HTTP_REFERER', '/'))
        else:
            Report.objects.create(
                reporting_user=request.user,
                reported_user=user,
                report_type=Report.USER,
                reason=reason
            )
            return redirect(request.META.get('HTTP_REFERER', '/'))

    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    user_books = Book.objects.filter(added_by=user).order_by('-created_at')[:3]
    is_match = _is_match(request.user, user)
    friend_status, friend_request_id = get_friend_data(request.user, user)

    context = {
        'profile_user': user,
        'profile': profile,
        'user_books': user_books,
        'books_count': user_books.count(),
        'is_match': is_match,
        'friend_status': friend_status,
        'friend_request_id': friend_request_id,
        'active_punishment': active_punishment
    }

    return render(request, 'users/user_profile.html', context)
@login_required
def chat_view(request, user_id, user2_id=None):
    if user2_id and request.user.is_superuser:
        user1 = get_object_or_404(User, id=user_id)
        user2 = get_object_or_404(User, id=user2_id)
        chat_messages = ChatMessage.objects.filter(
            (Q(sender=user1) & Q(receiver=user2)) |
            (Q(sender=user2) & Q(receiver=user1))
        ).order_by('timestamp')
        context = {
            'other_user': user2,
            'chat_messages': chat_messages,
            'is_admin_view': True,
            'reporter_user': user1,
            'reported_user': user2,
            'friend_status': None,
            'friend_request_id': None
        }
        return render(request, 'users/chat.html', context)
    other_user = get_object_or_404(User, id=user_id)
    if not request.user.is_superuser and not _is_match(request.user, other_user):
        return redirect('all_matches')
    chat_messages = ChatMessage.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user))
    ).order_by('timestamp')
    friend_status, friend_request_id = get_friend_data(request.user, other_user)
    is_blocked = UserBlock.objects.filter(
        Q(blocker=request.user, blocked=other_user) | 
        Q(blocker=other_user, blocked=request.user)
    ).exists()
    i_blocked_them = UserBlock.objects.filter(
        blocker=request.user, 
        blocked=other_user
    ).exists()
    context = {
        'other_user': other_user,
        'chat_messages': chat_messages,
        'friend_status': friend_status,
        'friend_request_id': friend_request_id,
        'is_blocked': is_blocked,
        'i_blocked_them': i_blocked_them,
    }

    return render(request, 'users/chat.html', context)
@login_required
def send_message_ajax(request, user_id):
    if request.method == 'POST':
        other_user = get_object_or_404(User, id=user_id)
        if not _is_match(request.user, other_user):
            return JsonResponse({'error': 'Nie jesteście matchami'}, status=403)
        message_text = request.POST.get('message', '').strip()
        if message_text:
            message = ChatMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                message=message_text
            )
            return JsonResponse({
                'success': True,
                'message': {
                    'id': message.id,
                    'sender': message.sender.username,
                    'message': message.message,
                    'timestamp': message.timestamp.strftime('%d.%m %H:%M'),
                    'is_own': True
                }
            })
        else:
            return JsonResponse({'error': 'Wiadomość nie może być pusta'}, status=400)
    return JsonResponse({'error': 'Nieprawidłowa metoda'}, status=405)
@login_required
def get_messages_ajax(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    if not _is_match(request.user, other_user):
        return JsonResponse({'error': 'Nie jesteście matchami'}, status=403)
    last_message_id = request.GET.get('last_message_id', 0)
    new_messages = ChatMessage.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user)),
        id__gt=last_message_id
    ).order_by('timestamp')
    messages_data = []
    for message in new_messages:
        messages_data.append({
            'id': message.id,
            'sender': message.sender.username,
            'message': message.message,
            'timestamp': message.timestamp.strftime('%d.%m %H:%M'),
            'is_own': message.sender == request.user
        })
    return JsonResponse({'messages': messages_data})

@login_required
def add_friend(request, user_id):
    user_to = get_object_or_404(User, id=user_id)

    if user_to != request.user:
        Friendship.objects.get_or_create(
            from_user=request.user,
            to_user=user_to
        )

    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def accept_friend(request, request_id):
    f_request = get_object_or_404(Friendship, id=request_id, to_user=request.user)
    f_request.accepted = True
    f_request.save()
    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_reports(request):
    reports = Report.objects.all().order_by('-created_at')
    return render(request, 'users/admin_reports.html', {
        'reports': reports
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def resolve_report(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    
    # Oznaczamy jako rozwiązane
    report.resolved = True
    report.resolved_by = request.user
    report.resolved_at = timezone.now()
    report.save()

    
    return redirect('admin_reports')




    
@login_required
def punishment_page(request):
    punishment = Punishment.objects.filter(
        user=request.user,
        is_active=True,
        end_date__gt=timezone.now()
    ).first()
    if not punishment:
        return redirect('profile')
    context = {
        'punishment': punishment
    }
    return render(request, 'users/punishment_page.html', context)
@login_required
def punish_user(request, user_id):
    if not request.user.is_staff:
        messages.error(request, 'Brak uprawnień.')
        return redirect('profile')
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        days = request.POST.get('days')
        if not reason or not days:
            messages.error(request, 'Podaj powód i liczbę dni.') 
        try:
            days = int(days)
            if days <= 0:
                raise ValueError()
        except ValueError:
            messages.error(request, 'Liczba dni musi być dodatnia.')
        existing_punishment = Punishment.objects.filter(
            user=user,
            is_active=True,
            end_date__gt=timezone.now()
        ).first()
        if existing_punishment:
            messages.warning(request, 'Użytkownik już ma aktywną karę.')
        end_date = timezone.now() + timedelta(days=days)
        Punishment.objects.create(
            user=user,
            punished_by=request.user,
            reason=reason,
            end_date=end_date
        )
        messages.success(request, f'Użytkownik {user.username} został ukarany na {days} dni.')
    return redirect('user_profile', user_id=user_id)
@login_required
def lift_punishment(request, user_id):
    if not request.user.is_staff:
        messages.error(request, 'Brak uprawnień.')
        return redirect('profile')
    user = get_object_or_404(User, id=user_id)
    punishment = Punishment.objects.filter(
        user=user,
        is_active=True,
        end_date__gt=timezone.now()
    ).first()
    if punishment:
        punishment.is_active = False
        punishment.lifted_by = request.user
        punishment.lifted_at = timezone.now()
        punishment.save()
        messages.success(request, f'Kara dla {user.username} została zniesiona.')
    else:
        messages.info(request, 'Użytkownik nie ma aktywnej kary.')
    return redirect('user_profile', user_id=user_id)


@login_required
def toggle_block_user(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    
    if target_user == request.user:
        messages.error(request, "Nie możesz zablokować siebie.")
        return redirect('profile')

    block_obj = UserBlock.objects.filter(blocker=request.user, blocked=target_user).first()
    
    if block_obj:
        block_obj.delete()
        messages.success(request, f"Użytkownik {target_user.username} został odblokowany.")
    else:
        UserBlock.objects.create(blocker=request.user, blocked=target_user)
        messages.success(request, f"Użytkownik {target_user.username} został zablokowany.")
        
 
    return redirect(request.META.get('HTTP_REFERER', 'home'))
<<<<<<< HEAD
def support_page(request):
    return render(request, 'users/support.html')
=======
@user_passes_test(lambda u: u.is_superuser)
def admin_book_view(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    report  = Report.objects.filter(
        reported_book=book,
        report_type=Report.BOOK
    ).first()
    context = {
        'book': book,
        'report': report
    }
    return render(request, 'users/admin_book_view.html', context)
@user_passes_test(lambda u: u.is_superuser)
def admin_delete_book(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)
        book.delete()
        messages.success(request, f'Książka "{book.title}" została usunięta.')
    return redirect('admin_reports')
>>>>>>> origin/main
