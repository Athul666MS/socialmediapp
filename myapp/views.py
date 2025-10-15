from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import User, Blog, Comment


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        number = request.POST.get('number')
        place = request.POST.get('place')
        gender = request.POST.get('gender')

        usr = User()
        usr.username = username
        usr.password = password
        usr.email = email
        usr.number = number
        usr.place = place
        usr.gender = gender
        usr.save()

        return redirect('login')

    return render(request, "register.html")


def login(request):
    if request.method == "POST":
        username = request.POST.get('username')


        try:
            user = User.objects.get(username=username)
            request.session['user'] = username
            return redirect('home')
        except User.DoesNotExist:
            messages.error(request, 'Invalid username or password!')
            return redirect('login')

    return render(request, "login.html")


def logout(request):
    if 'user' in request.session:
        del request.session['user']
    return redirect('login')


def home(request):
    username = request.session.get('user')

    if not username:
        return redirect('login')

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return redirect('login')

    blogs = Blog.objects.all().order_by('-created_at')

    return render(request, "home.html", {'blogs': blogs, 'user': user})


def createblog(request):
    username = request.session.get('user')

    if not username:
        return redirect('login')

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return redirect('login')

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            blog = Blog()
            blog.title = title
            blog.content = content
            blog.author = user
            blog.save()
            messages.success(request, 'Blog created successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Please fill all fields!')

    return render(request, "createblog.html", {'user': user})


def blogdetails(request, id):
    username = request.session.get('user')

    if not username:
        return redirect('login')

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return redirect('login')

    blog = get_object_or_404(Blog, id=id)


    if not request.session.get(f'viewed_blog_{id}'):
        blog.views += 1
        blog.save()
        request.session[f'viewed_blog_{id}'] = True

    context = {
        'blog': blog,
        'user': user
    }
    return render(request, "blogdetails.html", context)


def profile(request, id):
    username = request.session.get('user')

    if not username:
        return redirect('login')

    try:
        current_user = User.objects.get(username=username)
    except User.DoesNotExist:
        return redirect('login')

    profile_user = get_object_or_404(User, id=id)

    # Get all blogs by this user
    my_blogs = Blog.objects.filter(author=profile_user).order_by('-created_at')

    # Get blogs liked by this user - FIXED
    liked_blogs = profile_user.liked_blogs.all().order_by('-created_at')

    # If the above doesn't work, try this alternative:
    # liked_blogs = Blog.objects.filter(likes__id=profile_user.id).order_by('-created_at')

    # Get draft blogs
    draft_blogs = []

    # Calculate stats
    total_posts = my_blogs.count()
    total_likes = sum(blog.likes.count() for blog in my_blogs)
    total_comments = Comment.objects.filter(blog__author=profile_user).count()

    context = {
        'current_user': current_user,
        'profile_user': profile_user,
        'my_blogs': my_blogs,
        'liked_blogs': liked_blogs,
        'draft_blogs': draft_blogs,
        'total_posts': total_posts,
        'total_likes': total_likes,
        'total_comments': total_comments,
    }

    return render(request, "profile.html", context)
def like(request, id):

    username = request.session.get('user')

    if not username:
        messages.error(request, 'Please login to like posts!')
        return redirect('login')

    try:
        current_user = User.objects.get(username=username)
    except User.DoesNotExist:
        messages.error(request, 'User not found!')
        return redirect('login')

    if request.method == 'POST':
        blog = get_object_or_404(Blog, id=id)


        if current_user in blog.likes.all():
            blog.likes.remove(current_user)
        else:
            blog.likes.add(current_user)


        return redirect(request.META.get('HTTP_REFERER', 'home'))

    return redirect('home')


def add_comment(request, id):

    username = request.session.get('user')

    if not username:
        messages.error(request, 'Please login to comment!')
        return redirect('login')

    try:
        current_user = User.objects.get(username=username)
    except User.DoesNotExist:
        messages.error(request, 'User not found!')
        return redirect('login')

    if request.method == 'POST':
        blog = get_object_or_404(Blog, id=id)
        comment_text = request.POST.get('comment_text', '').strip()

        if comment_text:
            Comment.objects.create(
                blog=blog,
                author=current_user,
                text=comment_text
            )
            messages.success(request, 'Comment added successfully!')
        else:
            messages.error(request, 'Comment cannot be empty!')

    return redirect('blogdetails', id=id)


def delete_comment(request, id):

    username = request.session.get('user')

    if not username:
        messages.error(request, 'Please login first!')
        return redirect('login')

    try:
        current_user = User.objects.get(username=username)
    except User.DoesNotExist:
        messages.error(request, 'User not found!')
        return redirect('login')

    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=id)
        blog_id = comment.blog.id


        if comment.author == current_user:
            comment.delete()
            messages.success(request, 'Comment deleted successfully!')
        else:
            messages.error(request, 'You can only delete your own comments!')

        return redirect('blogdetails', id=blog_id)

    return redirect('home')


def comment(request, id):

    return redirect('blogdetails', id=id)


