def task_list(request):
    tasks = Task.objects.all()
    
    # Filtering
    if 'status' in request.GET:
        tasks = tasks.filter(status=request.GET['status'])
    
    # Sorting
    if 'sort' in request.GET:
        sort_by = request.GET['sort']
        # Validate sort_by to prevent SQL injection
        valid_sort_fields = ['name', 'due_date', 'status']  # Example valid fields
        if sort_by in valid_sort_fields:
            tasks = tasks.order_by(sort_by)
        else:
            # Handle invalid sort field
            tasks = tasks.order_by('name')  # Default sorting

    return render(request, 'runningTasks.html', {'tasks': tasks}) 