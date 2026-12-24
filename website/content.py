"""Public copy shared by all pages. Source: the dated résumé in media/resume."""

PROFILE = {
    "name": "Prince Tanwar",
    "title": "Software Engineer",
    "location": "Ghaziabad, Uttar Pradesh, India",
    "email": "pt534855@gmail.com",
    "intro": "I build backend services with Java and Spring Boot, and use Python to automate work with AI.",
    "about": (
        "I’m a final-year Computer Science Engineering student at Inderprastha Engineering College, "
        "graduating in 2027. Java is my primary language. I work with REST APIs, databases and "
        "AI agents, drawing on data structures, algorithms and object-oriented design."
    ),
    "focus": (
        "I like testing what happens when something goes wrong. In STAYCORE, I checked that the "
        "booking API rejects conflicting reservations. In AEGIS, I replayed incidents to see "
        "whether the system could identify the cause and recommend a recovery action."
    ),
}
SOCIAL = [
    ("GitHub", "github", "https://github.com/prrincetanwar"),
    ("LinkedIn", "linkedin", "https://www.linkedin.com/in/princetanwar/"),
    ("LeetCode", "code-slash", "https://leetcode.com/u/prrincetanwar/"),
]
SECTIONS = [
    "Home",
    "About",
    "Skills",
    "Experience",
    "Projects",
    "Education",
    "Certifications",
    "Achievements",
    "Contact",
]
EXPERIENCE = [
    {
        "title": "Agentic Process Automation as a Service Intern",
        "employer": "Eduskill",
        "dates": "Nov 2026 – Dec 2026",
        "points": [
            "Built an AI workflow that extracted and validated invoice data to reduce manual entry.",
            "Combined an AI agent with business rules to route invoices and flag exceptions for human review.",
            "Tested invoices with missing or incorrect fields to check extraction accuracy and error handling.",
        ],
    },
    {
        "title": "Java Full Stack Development & Projects Intern",
        "employer": "Eduskill",
        "dates": "Jun 2026 – Jul 2026",
        "points": [
            "Developed Java components using object-oriented design.",
            "Integrated frontend and backend features and used database operations and debugging to verify their behavior.",
        ],
    },
]
SKILLS = [
    ("Programming", "terminal", ["Java (primary)", "Python", "C", "SQL"]),
    ("Core computer science", "cpu", ["DSA", "OOP", "DBMS", "Operating systems", "Computer networks"]),
    ("Backend & APIs", "hdd-stack", ["Spring Boot", "REST APIs", "Node.js", "FastAPI", "RabbitMQ"]),
    ("Frontend", "window-stack", ["HTML", "CSS", "JavaScript", "React.js"]),
    ("Databases", "database", ["MySQL", "PostgreSQL", "Redis", "pgvector"]),
    (
        "Cloud & deployment",
        "cloud",
        ["AWS Cloud Practitioner knowledge", "Docker", "Docker Compose", "Nginx"],
    ),
    ("AI & automation", "diagram-3", ["LangGraph", "Ollama", "RAG", "Scikit-learn", "Streamlit"]),
    ("Developer tools", "tools", ["Git", "GitHub", "Postman", "IntelliJ IDEA", "VS Code", "Excalidraw"]),
    (
        "Collaboration",
        "people",
        [
            "Problem solving",
            "Analytical thinking",
            "Teamwork",
            "Communication",
            "Leadership",
            "Time management",
        ],
    ),
]
FEATURED = [
    {
        "slug": "staycore",
        "name": "STAYCORE",
        "icon": "buildings",
        "subtitle": "Hotel management system",
        "description": "A Spring Boot API for checking rooms, quoting prices and managing hotel reservations.",
        "tech": [
            "Java 21",
            "Spring Boot",
            "PostgreSQL",
            "Redis",
            "RabbitMQ",
            "Docker Compose",
            "Nginx",
            "Python",
        ],
        "features": [
            "Built REST endpoints for room availability, price quotes, reservations, mock payments and cancellations.",
            "Ran two Spring Boot instances behind Nginx with Docker Compose. Both passed health checks.",
            "Passed all 11 API smoke checks, including HTTP 403 for unauthorized access and HTTP 409 for a conflicting reservation.",
        ],
        "github": "https://github.com/prrincetanwar/staycore",
        "categories": ["backend", "java"],
    },
    {
        "slug": "nexora",
        "name": "Trustworthy AI and Critical Infrastructure",
        "icon": "diagram-3",
        "subtitle": "Post-quantum migration planning",
        "description": "A dashboard that maps cryptographic assets and their dependencies to help teams plan a phased migration.",
        "tech": [
            "Python",
            "Streamlit",
            "NetworkX",
            "Scikit-learn",
            "Pandas",
            "NumPy",
            "Plotly",
            "psutil",
        ],
        "features": [
            "Built an AI-assisted inventory of cryptographic assets.",
            "Used dependency graphs, impact assessments and risk scores to plan migration phases.",
            "Created a Streamlit dashboard to explore dependencies, compare migration scenarios and review recommendations.",
        ],
        "github": "https://github.com/prrincetanwar/nexora",
        "categories": ["ai", "python"],
    },
    {
        "slug": "aegis",
        "name": "AEGIS",
        "icon": "shield-check",
        "subtitle": "AI-powered incident response",
        "description": "Nine AI agents monitor six services, identify incident causes and coordinate recovery with human approval.",
        "tech": [
            "Python",
            "FastAPI",
            "LangGraph",
            "Ollama",
            "PostgreSQL",
            "pgvector",
            "Redis",
            "RabbitMQ",
            "React",
            "Docker",
        ],
        "features": [
            "Connected nine LangGraph agents to a FastAPI service to monitor six services.",
            "Matched root causes and recovery actions in all 10 replayed incidents using Qwen 2.5 3B and retrieval-augmented generation (RAG).",
            "Resolved 10 controlled service failures using policy checks, approvals and post-recovery health checks.",
        ],
        "github": "https://github.com/prrincetanwar/AEGIS",
        "categories": ["backend", "ai", "python", "frontend"],
    },
]
ADDITIONAL = [
    {
        "slug": "evexa",
        "name": "EVEXA",
        "icon": "calendar3",
        "subtitle": "Event management web application",
        "description": "A Django app for discovering, creating and managing events.",
        "tech": ["Django", "Python", "HTML", "CSS", "JavaScript", "SQLite"],
        "features": [
            "Users can sign in and create events.",
            "Search and filters help visitors find events on mobile and desktop.",
        ],
        "categories": ["django", "python", "backend", "frontend"],
    },
    {
        "slug": "codehub",
        "name": "CodeHub",
        "icon": "folder2-open",
        "subtitle": "Mini code repository platform",
        "description": "A responsive workspace for developers to organize code repositories.",
        "tech": ["TypeScript", "JavaScript", "CSS"],
        "features": [
            "Organized repository management into modular components.",
            "Built a responsive interface for working with code repositories across screen sizes.",
        ],
        "categories": ["frontend"],
    },
]
PROJECTS = {p["slug"]: p for p in FEATURED + ADDITIONAL}
FILTERS = {
    "all": "All",
    "backend": "Backend",
    "java": "Java",
    "python": "Python",
    "ai": "AI",
    "frontend": "Frontend",
    "django": "Django",
}
EDUCATION = [
    (
        "Aug 2023 – Aug 2027",
        "B.Tech in Computer Science Engineering",
        "Inderprastha Engineering College, Ghaziabad · AKTU",
        "Final year · Expected graduation in 2027",
    ),
    (
        "Apr 2021 – Apr 2023",
        "Secondary & senior secondary education",
        "Sarvodaya Bal Vidyalaya, Vivek Vihar, Delhi",
        "Class X · 85%   /   Class XII · 70%",
    ),
]
CERTIFICATIONS = [
    ("Python Full Stack Developer", "Edunet Foundation"),
    ("Programming and problem solving in C and Java", "NPTEL"),
    ("Software Programmer", "PMKVY"),
    ("IoT for Cyber Physical System", "iHUB DivyaSampark"),
    ("SIG Java", "ACM"),
]
ACHIEVEMENTS = [("Top 10 in CUET", "Engineering Graphics"), ("IEEE membership", "2023–24 · One year")]
