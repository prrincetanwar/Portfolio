from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.shortcuts import redirect, render

from .forms import ContactForm

PORTFOLIO_PROFILE = {
    'name': 'Prince Tanwar',
    'title': 'Python Full Stack Developer',
    'location': 'Ghaziabad, Uttar Pradesh, India',
    'objective': (
        'Motivated and detail-oriented B.Tech Computer Science student with a strong foundation in '
        'Python, Django, JavaScript, HTML, CSS, SQL, and software development principles. Passionate '
        'about designing, developing, and maintaining scalable full-stack web applications with clean, '
        'efficient, and maintainable code. Eager to contribute as a Python Full Stack Developer by '
        'applying problem-solving skills, collaborating with cross-functional teams, and continuously '
        'learning modern technologies to build innovative software solutions.'
    ),
    'typing_texts': [
        'Python Developer',
        'Django Developer',
        'Full Stack Developer',
        'Problem Solver',
        'Open Source Learner',
    ],
}

SKILL_CATEGORIES = [
    {
        'title': 'Programming Languages',
        'icon': 'bi-code-slash',
        'skills': [
            {'name': 'Java', 'level': 90},
            {'name': 'Python', 'level': 92},
            {'name': 'C', 'level': 82},
            {'name': 'JavaScript', 'level': 88},
            {'name': 'SQL', 'level': 84},
        ],
    },
    {
        'title': 'Frontend',
        'icon': 'bi-window-stack',
        'skills': [
            {'name': 'HTML5', 'level': 95},
            {'name': 'CSS3', 'level': 93},
            {'name': 'JavaScript', 'level': 88},
            {'name': 'Responsive Design', 'level': 92},
            {'name': 'Bootstrap', 'level': 90},
        ],
    },
    {
        'title': 'Backend',
        'icon': 'bi-server',
        'skills': [
            {'name': 'Django', 'level': 91},
            {'name': 'Python', 'level': 92},
            {'name': 'REST API Basics', 'level': 78},
        ],
    },
    {
        'title': 'Database',
        'icon': 'bi-database',
        'skills': [
            {'name': 'SQLite', 'level': 88},
            {'name': 'SQL', 'level': 87},
            {'name': 'RDBMS', 'level': 83},
        ],
    },
    {
        'title': 'Core Subjects',
        'icon': 'bi-journal-bookmark',
        'skills': [
            {'name': 'DSA', 'level': 82},
            {'name': 'OOP', 'level': 90},
            {'name': 'DBMS', 'level': 86},
            {'name': 'Operating System', 'level': 80},
            {'name': 'Computer Networks', 'level': 78},
        ],
    },
    {
        'title': 'Developer Tools',
        'icon': 'bi-tools',
        'skills': [
            {'name': 'Git', 'level': 88},
            {'name': 'GitHub', 'level': 90},
            {'name': 'VS Code', 'level': 94},
            {'name': 'IntelliJ IDEA', 'level': 82},
            {'name': 'MS Office', 'level': 86},
        ],
    },
    {
        'title': 'Soft Skills',
        'icon': 'bi-people',
        'skills': [
            {'name': 'Problem Solving', 'level': 94},
            {'name': 'Leadership', 'level': 84},
            {'name': 'Communication', 'level': 88},
            {'name': 'Team Collaboration', 'level': 90},
            {'name': 'Time Management', 'level': 87},
            {'name': 'Adaptability', 'level': 89},
            {'name': 'Quick Learning', 'level': 95},
        ],
    },
]

PROJECTS = [
    {
        'name': 'EVEXA',
        'slug': 'evexa',
        'subtitle': 'Event Management Web Application',
        'tech': ['Django', 'Python', 'HTML', 'CSS', 'JavaScript', 'SQLite'],
        'description': 'Developed a full-stack event management application enabling users to discover, create and manage events.',
        'features': [
            'User Authentication',
            'Event Creation',
            'Event Search',
            'Event Filtering',
            'Responsive Design',
        ],
        'view_url': '/projects/#evexa',
        'live_url': '',
        'github_url': '',
    },
    {
        'name': 'CodeHub',
        'slug': 'codehub',
        'subtitle': 'Mini Code Repository Platform',
        'tech': ['TypeScript', 'JavaScript', 'CSS'],
        'description': 'Developed a GitHub-inspired repository platform supporting repository management with modular architecture and responsive design.',
        'features': [
            'Repository Management',
            'Modular Architecture',
            'Responsive UI',
            'Developer-Oriented Workflow',
        ],
        'view_url': '/projects/#codehub',
        'live_url': '',
        'github_url': '',
    },
]

EDUCATION = [
    {
        'degree': 'Bachelor of Technology',
        'course': 'Computer Science Engineering',
        'institution': 'Inderprastha Engineering College',
        'board': 'AKTU',
        'year': '2027',
        'status': 'Final Year',
    },
    {
        'degree': 'Class XII',
        'course': 'CBSE',
        'institution': 'School Education',
        'board': 'CBSE',
        'year': '2023',
        'status': 'Completed',
    },
    {
        'degree': 'Class X',
        'course': 'CBSE',
        'institution': 'School Education',
        'board': 'CBSE',
        'year': '2021',
        'status': 'Completed',
    },
]

CERTIFICATIONS = [
    'Python Full Stack Developer - Edunet Foundation',
    'NPTEL Programming in Java',
    'NPTEL Programming in C',
    'PMKVY Software Programmer',
    'IoT for Cyber Physical System',
    'IEEE Membership',
    'SIG Java by ACM',
    'Smart India Hackathon Participation',
]

ACHIEVEMENTS = [
    'Top 10 Rank in CUET (Engineering Graphics)',
]

STATS = [
    {'label': 'Projects', 'value': '02+'},
    {'label': 'Technologies', 'value': '15+'},
    {'label': 'Certifications', 'value': '08'},
    {'label': 'Problem Solving', 'value': '94%'},
]

GITHUB_STATS = [
    {'label': 'GitHub Stats', 'detail': 'Connect your GitHub profile to show live contributions.'},
    {'label': 'Contribution Graph', 'detail': 'Animated heatmap placeholder for open-source activity.'},
    {'label': 'Top Languages', 'detail': 'Python, JavaScript, TypeScript, SQL.'},
    {'label': 'Streak Stats', 'detail': 'Daily consistency indicator.'},
]

LEETCODE_STATS = [
    {'label': 'Problems Solved', 'value': '250+'},
    {'label': 'Ranking', 'value': 'Top 15%'},
    {'label': 'Contest Rating', 'value': 'Placeholder'},
]

SOCIAL_LINKS = [
    {
        'label': 'GitHub',
        'icon': 'bi-github',
        'url': 'https://github.com/prrincetomar',
        'external': True,
    },
    {
        'label': 'LinkedIn',
        'icon': 'bi-linkedin',
        'url': 'https://www.linkedin.com/in/prrincetomar/',
        'external': True,
    },
    {
        'label': 'LeetCode',
        'icon': 'bi-lightning-charge',
        'url': 'https://leetcode.com/u/prrincetomar/',
        'external': True,
    },
    {'label': 'Email', 'icon': 'bi-envelope', 'url': '/contact/', 'external': False},
]


def get_portfolio_context(form=None, active_page='home'):
    return {
        'profile': PORTFOLIO_PROFILE,
        'skill_categories': SKILL_CATEGORIES,
        'projects': PROJECTS,
        'education': EDUCATION,
        'certifications': CERTIFICATIONS,
        'achievements': ACHIEVEMENTS,
        'stats': STATS,
        'github_stats': GITHUB_STATS,
        'leetcode_stats': LEETCODE_STATS,
        'social_links': SOCIAL_LINKS,
        'contact_form': form or ContactForm(),
        'active_page': active_page,
    }


def home(request):
    return render(request, 'index.html', get_portfolio_context(active_page='home'))


def about(request):
    return render(request, 'about.html', get_portfolio_context(active_page='about'))


def projects(request):
    return render(request, 'projects.html', get_portfolio_context(active_page='projects'))


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully. I will get back to you soon.')
            return redirect('contact')
        messages.error(request, 'Please review the form and correct the highlighted fields.')
    else:
        form = ContactForm()

    return render(request, 'contact.html', get_portfolio_context(form=form, active_page='contact'))


def _escape_pdf_text(text):
    return text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def build_resume_pdf():
    text_lines = [
        'Prince Tanwar',
        'Python Full Stack Developer',
        'Portfolio Summary',
        'Skilled in Python, Django, JavaScript, HTML, CSS, Bootstrap, SQL, and scalable web applications.',
        'Open-source learner with a strong focus on problem solving and clean software architecture.',
    ]

    content_commands = ['BT', '/F1 22 Tf', '72 740 Td']
    for index, line in enumerate(text_lines):
        escaped_line = _escape_pdf_text(line)
        if index == 0:
            content_commands.append(f'({escaped_line}) Tj')
            content_commands.append('0 -34 Td')
            content_commands.append('/F1 14 Tf')
        else:
            content_commands.append(f'({escaped_line}) Tj')
            content_commands.append('0 -22 Td')
    content_commands.append('ET')
    content_stream = '\n'.join(content_commands).encode('latin-1')

    objects = [
        b'1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n',
        b'2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n',
        b'3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n',
        f'4 0 obj << /Length {len(content_stream)} >> stream\n'.encode('latin-1') + content_stream + b'\nendstream endobj\n',
        b'5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n',
    ]

    pdf_parts = [b'%PDF-1.4\n']
    offsets = [0]
    current_offset = len(pdf_parts[0])

    for obj in objects:
        offsets.append(current_offset)
        pdf_parts.append(obj)
        current_offset += len(obj)

    xref_offset = current_offset
    xref_lines = [f'xref\n0 {len(objects) + 1}\n'.encode('latin-1'), b'0000000000 65535 f \n']
    for offset in offsets[1:]:
        xref_lines.append(f'{offset:010d} 00000 n \n'.encode('latin-1'))

    trailer = f'trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n'.encode('latin-1')
    return b''.join(pdf_parts + xref_lines + [trailer])


def download_resume(request):
    resume_path = settings.RESUME_FILE
    if resume_path.exists() and resume_path.is_file():
        return FileResponse(resume_path.open('rb'), as_attachment=True, filename=resume_path.name)

    response = HttpResponse(build_resume_pdf(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Prince_Tanwar_Resume.pdf"'
    return response


def admin_login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('/admin/')
        messages.info(request, 'You are already logged in.')
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)
    form.fields['username'].widget.attrs.update(
        {
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter your username',
            'autocomplete': 'username',
            'aria-label': 'Username',
        }
    )
    form.fields['password'].widget.attrs.update(
        {
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
            'aria-label': 'Password',
        }
    )
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            if not user.is_staff:
                messages.error(request, 'You are authenticated, but admin access is restricted to authorized staff accounts.')
                return redirect('admin_login')

            login(request, user)
            messages.success(request, 'Login successful. Redirecting to the admin dashboard.')
            return redirect('/admin/')

        messages.error(request, 'Invalid username or password. Please try again.')

    context = get_portfolio_context(active_page='admin_login')
    context['auth_form'] = form
    return render(request, 'login.html', context)


def admin_logout_view(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
    return redirect('admin_login')


def robots_txt(request):
    lines = [
        'User-agent: *',
        'Allow: /',
        'Sitemap: /sitemap.xml',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


def sitemap_xml(request):
    base_url = request.build_absolute_uri('/').rstrip('/')
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{base_url}/</loc></url>
  <url><loc>{base_url}/about/</loc></url>
  <url><loc>{base_url}/projects/</loc></url>
  <url><loc>{base_url}/contact/</loc></url>
  <url><loc>{base_url}/admin-login/</loc></url>
</urlset>'''
    return HttpResponse(xml, content_type='application/xml')


def custom_404(request, exception):
    return render(request, '404.html', get_portfolio_context(active_page='404'), status=404)


def custom_403(request, exception):
    return render(request, '403.html', get_portfolio_context(active_page='403'), status=403)


def custom_500(request):
    return render(request, '500.html', get_portfolio_context(active_page='500'), status=500)
