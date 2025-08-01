# TaskMaster Pro - Advanced Todo Management System

![TaskMaster Pro](https://img.shields.io/badge/TaskMaster-Pro-blue.svg)
![Django](https://img.shields.io/badge/Django-4.2+-green.svg)
![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

A comprehensive, feature-rich task management application built with Django that helps individuals and teams organize, prioritize, and track their work efficiently.

## 🌟 Features

### Core Task Management
- ✅ **Smart Task Creation** - Create tasks with detailed descriptions, categories, and priorities
- 📅 **Due Date Management** - Set due dates with intelligent overdue detection
- 🏷️ **Category & Tag System** - Organize tasks with custom categories and colorful tags
- 📊 **Progress Tracking** - Track task progress with percentage completion
- 🔄 **Status Management** - Pending, In Progress, Completed, and Overdue statuses
- 📝 **Rich Descriptions** - Support for detailed task descriptions and notes

### Advanced Features
- 🔔 **Smart Notifications** - Email notifications and in-app alerts
- 📈 **Analytics Dashboard** - Productivity insights and completion statistics
- 🎯 **Priority Levels** - High, Medium, and Low priority classification
- ⏱️ **Time Tracking** - Estimated vs actual time logging
- 🔁 **Recurring Tasks** - Daily, weekly, monthly, and yearly recurrence patterns
- 📎 **File Attachments** - Attach files and documents to tasks
- 💬 **Task Comments** - Collaborative commenting system
- 📋 **Task Templates** - Reusable task templates for common workflows

### User Experience
- 🌙 **Dark/Light Mode** - Toggle between themes
- 📱 **Responsive Design** - Works perfectly on all devices
- 🔍 **Advanced Search** - Find tasks quickly with powerful search
- 📊 **Data Export** - Export tasks to PDF and CSV formats
- 🎨 **Modern UI** - Beautiful, intuitive interface with smooth animations
- ⚡ **Fast Performance** - Optimized for speed and efficiency

### Security & Privacy
- 🔐 **Secure Authentication** - Email verification and password reset
- 🛡️ **Data Encryption** - Encrypted user IDs and sensitive data
- 👤 **User Profiles** - Customizable profiles with avatars
- 🔒 **Privacy Controls** - Complete control over your data

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Django 4.2 or higher
- PostgreSQL (recommended) or SQLite
- Redis (for Celery tasks)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/taskmaster-pro.git
   cd taskmaster-pro
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Database Setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Generate Encryption Key**
   ```bash
   python generate_keys.py
   ```

7. **Run the application**
   ```bash
   python manage.py runserver
   ```

8. **Start Celery (for background tasks)**
   ```bash
   celery -A Todo_List worker --loglevel=info
   ```

Visit `http://localhost:8000` to access the application.

## 📁 Project Structure

```
Todo_List/
├── Todo_List/                 # Main project directory
│   ├── settings.py           # Django settings
│   ├── urls.py              # URL configuration
│   ├── celery.py            # Celery configuration
│   └── wsgi.py              # WSGI configuration
├── Todo_List_App/            # Main application
│   ├── models.py            # Database models
│   ├── views.py             # View functions
│   ├── forms.py             # Django forms
│   ├── tasks.py             # Celery tasks
│   ├── utils.py             # Utility functions
│   └── templatetags/        # Custom template tags
├── templates/                # HTML templates
│   ├── base.html            # Base template
│   ├── home.html            # Homepage
│   ├── authentication.html   # Login/Register
│   ├── createTask.html      # Task creation
│   ├── runningTasks.html    # Active tasks
│   ├── completedTasks.html  # Completed tasks
│   ├── profile.html         # User profile
│   └── notifications.html   # Notifications
├── static/                   # Static files
│   ├── css/                 # Stylesheets
│   ├── js/                  # JavaScript files
│   ├── images/              # Images
│   └── favicon/             # Favicon files
├── media/                    # User uploads
└── requirements.txt          # Python dependencies
```

## 🎨 UI/UX Features

### Modern Design System
- **CSS Variables** - Consistent theming across the application
- **Smooth Animations** - Micro-interactions for better user experience
- **Responsive Grid** - Mobile-first responsive design
- **Glass Morphism** - Modern glass effect elements
- **Gradient Backgrounds** - Beautiful gradient color schemes

### Interactive Elements
- **Hover Effects** - Subtle hover animations
- **Loading States** - Visual feedback for user actions
- **Progress Bars** - Visual progress indicators
- **Status Badges** - Color-coded status indicators
- **Icon System** - FontAwesome icons throughout

### Accessibility
- **Keyboard Navigation** - Full keyboard accessibility
- **Screen Reader Support** - ARIA labels and semantic HTML
- **Color Contrast** - WCAG compliant color schemes
- **Focus Indicators** - Clear focus states

## 📊 Database Schema

### Core Models

#### Task Model
```python
class Task(models.Model):
    taskTitle = models.CharField(max_length=200)
    description = models.TextField(max_length=1000)
    category = models.ForeignKey(Category)
    dueDate = models.DateTimeField()
    status = models.CharField(choices=STATUS_CHOICES)
    important = models.CharField(choices=IMPORTANCE_CHOICES)
    progress_percentage = models.IntegerField(default=0)
    estimated_hours = models.DecimalField()
    actual_hours = models.DecimalField()
    tags = models.ManyToManyField(Tag)
    # ... additional fields
```

#### Category Model
```python
class Category(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField()
    color = models.CharField(max_length=7)
    icon = models.CharField(max_length=50)
    user = models.ForeignKey(CustomUser)
```

#### Tag Model
```python
class Tag(models.Model):
    name = models.CharField(max_length=30)
    color = models.CharField(max_length=7)
    user = models.ForeignKey(CustomUser)
```

## 🔧 Configuration

### Environment Variables
```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/taskmaster

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Security
SECRET_KEY=your-secret-key
FERNET_KEY=your-fernet-key

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Debug
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Email Setup
1. Enable 2-factor authentication on your Gmail account
2. Generate an app-specific password
3. Use the app password in EMAIL_HOST_PASSWORD

## 📱 API Endpoints

### Task Management
- `GET /tasks/running/` - List active tasks
- `GET /tasks/completed/` - List completed tasks
- `POST /tasks/create/` - Create new task
- `PUT /tasks/edit/<task_id>/` - Update task
- `DELETE /tasks/delete/<task_id>/` - Delete task
- `POST /tasks/mark-completed/<task_id>/` - Mark task as completed

### Categories
- `GET /categories/all/` - List all categories
- `POST /categories/add/` - Create new category
- `DELETE /categories/<category_id>/delete/` - Delete category

### User Management
- `GET /account/` - User profile
- `POST /signup/` - User registration
- `POST /signin/` - User login
- `GET /notifications/` - User notifications

## 🧪 Testing

Run the test suite:
```bash
python manage.py test
```

Run specific tests:
```bash
python manage.py test Todo_List_App.tests.TestTaskModel
```

## 📈 Performance Optimization

### Database Optimization
- **Indexes** - Strategic database indexes for common queries
- **Query Optimization** - Efficient ORM queries with select_related and prefetch_related
- **Connection Pooling** - Database connection pooling for better performance

### Caching
- **Template Caching** - Cache frequently used templates
- **Query Caching** - Cache expensive database queries
- **Static File Caching** - Efficient static file serving

### Frontend Optimization
- **CSS Minification** - Compressed CSS files
- **Image Optimization** - Optimized images and lazy loading
- **JavaScript Bundling** - Efficient JavaScript loading

## 🔒 Security Features

### Authentication & Authorization
- **Email Verification** - Mandatory email verification
- **Password Strength** - Strong password requirements
- **Rate Limiting** - Protection against brute force attacks
- **Session Management** - Secure session handling

### Data Protection
- **CSRF Protection** - Cross-site request forgery protection
- **XSS Prevention** - Cross-site scripting prevention
- **SQL Injection Protection** - Django ORM protection
- **Data Encryption** - Sensitive data encryption

## 🚀 Deployment

### Production Setup

1. **Environment Configuration**
   ```bash
   export DEBUG=False
   export ALLOWED_HOSTS=yourdomain.com
   ```

2. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

3. **Database Migration**
   ```bash
   python manage.py migrate
   ```

4. **Gunicorn Setup**
   ```bash
   gunicorn Todo_List.wsgi:application
   ```

### Docker Deployment
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "Todo_List.wsgi:application"]
```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guide
- Write comprehensive tests
- Update documentation
- Use meaningful commit messages

## 📝 Changelog

### Version 2.0.0 (Latest)
- ✨ Enhanced UI with modern design system
- 🏷️ Added tag system for better organization
- 📊 Implemented analytics dashboard
- 💬 Added task commenting system
- 📎 File attachment support
- 🔁 Recurring task functionality
- ⏱️ Time tracking features
- 🎨 Dark/Light mode toggle

### Version 1.0.0
- 📝 Basic task management
- 📅 Due date tracking
- 🏷️ Category system
- 🔔 Email notifications
- 👤 User authentication
- 📊 Export functionality

## 🐛 Known Issues

- [ ] Mobile keyboard sometimes covers input fields
- [ ] Large file uploads may timeout
- [ ] Email notifications may be delayed during high traffic

## 📞 Support

- **Documentation**: [Wiki](https://github.com/yourusername/taskmaster-pro/wiki)
- **Issues**: [GitHub Issues](https://github.com/yourusername/taskmaster-pro/issues)
- **Email**: nahiannazeeb19@gmail.com
- **Telegram**: [@n4h14n](https://t.me/n4h14n)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Django community for the amazing framework
- Bootstrap team for the UI components
- FontAwesome for the beautiful icons
- All contributors who helped improve this project

## 🔮 Future Roadmap

- [ ] **Mobile App** - React Native mobile application
- [ ] **Team Collaboration** - Multi-user project management
- [ ] **Calendar Integration** - Google Calendar sync
- [ ] **AI Suggestions** - Smart task prioritization
- [ ] **Workflow Automation** - Zapier integration
- [ ] **Advanced Analytics** - Detailed productivity reports
- [ ] **Third-party Integrations** - Slack, Trello, Asana
- [ ] **Offline Support** - Progressive Web App features

---

**Built with ❤️ by the TaskMaster Pro Team**

*Transform your productivity with intelligent task management.*