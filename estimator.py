"""Transparent, illustrative compensation heuristics for the Streamlit app."""

from dataclasses import dataclass


ROLE_ANCHORS_LPA = {
    "Software engineering": 18.0,
    "Data and analytics": 15.0,
    "Product management": 22.0,
    "Design and UX": 14.0,
    "Marketing": 12.0,
    "Sales": 14.0,
    "Finance": 15.0,
    "Human resources": 11.0,
    "Operations": 12.0,
    "Healthcare": 10.0,
    "Education and training": 8.0,
    "Legal": 12.0,
    "Core engineering": 10.0,
    "Architecture and construction": 10.0,
    "Science and research": 10.0,
    "Media and communications": 10.0,
    "Customer support": 8.0,
    "Hospitality and tourism": 8.0,
    "Logistics and supply chain": 10.0,
    "Public services": 9.0,
    "Agriculture and environment": 8.0,
    "Skilled trades": 7.0,
    "Banking and insurance": 13.0,
    "Retail": 8.0,
    "Arts and entertainment": 10.0,
    "Sports and fitness": 8.0,
    "Real estate": 10.0,
    "Other": 12.0,
}

ROLE_SKILLS = {
    "Software engineering": (
        "System design", "Cloud", "Testing", "Backend", "Frontend",
        "Mobile development", "DevOps", "Cybersecurity", "Databases", "Code review",
    ),
    "Data and analytics": (
        "SQL", "Python", "Statistics", "Data visualization", "Machine learning",
        "Excel", "Business intelligence", "Data cleaning", "Experiment design", "Forecasting",
    ),
    "Product management": (
        "Roadmapping", "Analytics", "User research", "Strategy", "Prioritization",
        "Requirements writing", "Stakeholder management", "Product launches",
        "Experimentation", "Go-to-market planning",
    ),
    "Design and UX": (
        "User research", "Prototyping", "Interaction design", "Accessibility", "Design systems",
        "Visual design", "Usability testing", "Wireframing", "Information architecture", "Figma",
    ),
    "Marketing": (
        "Content strategy", "SEO", "Campaign analytics", "Lifecycle marketing", "Brand",
        "Social media", "Email marketing", "Paid advertising", "Market research", "Copywriting",
    ),
    "Sales": (
        "Pipeline management", "Negotiation", "Discovery", "Forecasting", "Account strategy",
        "Lead generation", "Relationship building", "Presentation", "CRM", "Closing",
    ),
    "Finance": (
        "Financial modeling", "Forecasting", "Accounting", "Business analysis", "Risk",
        "Budgeting", "Tax preparation", "Auditing", "Cash flow management", "Excel",
    ),
    "Human resources": (
        "People analytics", "Recruiting", "Employee relations", "Compensation", "HR systems",
        "Onboarding", "Performance management", "Learning and development",
        "Workforce planning", "Employment law",
    ),
    "Operations": (
        "Process improvement", "Project management", "Analytics", "Vendor management", "Planning",
        "Quality management", "Resource allocation", "Business continuity",
        "Standard operating procedures", "Change management",
    ),
    "Healthcare": (
        "Patient care", "Clinical assessment", "Medical records", "Patient safety",
        "Healthcare communication", "Medication administration", "Vital signs monitoring",
        "Infection prevention", "Care planning", "Clinical documentation",
    ),
    "Education and training": (
        "Lesson planning", "Instruction", "Assessment", "Curriculum design", "Classroom management",
        "Student mentoring", "Special education", "Learning technology",
        "Differentiated instruction", "Training facilitation",
    ),
    "Legal": (
        "Legal research", "Contract drafting", "Case management", "Negotiation", "Compliance",
        "Legal writing", "Litigation support", "Due diligence", "Client counseling", "Regulatory analysis",
    ),
    "Core engineering": (
        "CAD", "Quality control", "Manufacturing", "Safety", "Technical design",
        "Product testing", "Lean manufacturing", "Failure analysis",
        "Materials selection", "Process validation",
    ),
    "Architecture and construction": (
        "Building codes", "CAD", "Construction planning", "Site management", "Cost estimation",
        "Building information modeling", "Architectural drafting", "Contract administration",
        "Structural coordination", "Health and safety",
    ),
    "Science and research": (
        "Research methods", "Laboratory techniques", "Data analysis", "Scientific writing", "Experiment design",
        "Literature review", "Sample preparation", "Statistical analysis",
        "Research ethics", "Technical reporting",
    ),
    "Media and communications": (
        "Writing", "Editing", "Public relations", "Video production", "Storytelling",
        "Media relations", "Interviewing", "Social media publishing",
        "Audio production", "Content planning",
    ),
    "Customer support": (
        "Customer communication", "Issue resolution", "CRM", "Product knowledge", "Service quality",
        "Complaint handling", "De-escalation", "Customer onboarding",
        "Knowledge base writing", "Service-level management",
    ),
    "Hospitality and tourism": (
        "Guest services", "Food safety", "Event planning", "Reservations", "Service operations",
        "Front desk operations", "Menu planning", "Housekeeping operations",
        "Tour planning", "Guest complaint resolution",
    ),
    "Logistics and supply chain": (
        "Inventory management", "Procurement", "Logistics planning", "Demand forecasting", "Warehouse operations",
        "Transportation planning", "Supplier relations", "Order fulfillment",
        "Fleet coordination", "Customs documentation",
    ),
    "Public services": (
        "Policy analysis", "Public administration", "Community engagement", "Program management", "Regulatory compliance",
        "Public budgeting", "Grant administration", "Constituent services",
        "Government procurement", "Program evaluation",
    ),
    "Agriculture and environment": (
        "Crop management", "Environmental assessment", "Sustainability", "Soil science", "Resource management",
        "Irrigation management", "Pest management", "Biodiversity monitoring",
        "Environmental sampling", "Farm operations",
    ),
    "Skilled trades": (
        "Equipment maintenance", "Electrical safety", "Troubleshooting", "Installation", "Quality inspection",
        "Blueprint reading", "Hand and power tools", "Preventive maintenance",
        "Welding", "Building systems repair",
    ),
    "Banking and insurance": (
        "Risk assessment", "Underwriting", "Credit analysis", "Claims management", "Regulatory compliance",
        "Loan processing", "Fraud detection", "Portfolio analysis",
        "Customer due diligence", "Policy servicing",
    ),
    "Retail": (
        "Merchandising", "Store operations", "Inventory management", "Customer service", "Retail analytics",
        "Visual merchandising", "Point-of-sale systems", "Loss prevention",
        "Product replenishment", "Store scheduling",
    ),
    "Arts and entertainment": (
        "Performance", "Creative production", "Digital media", "Art direction", "Audience engagement",
        "Music production", "Lighting and sound", "Set design",
        "Casting", "Creative collaboration",
    ),
    "Sports and fitness": (
        "Coaching", "Personal training", "Sports science", "Fitness assessment", "Program design",
        "Exercise instruction", "Athlete development", "Injury prevention",
        "Strength and conditioning", "Nutrition coaching",
    ),
    "Real estate": (
        "Property management", "Real estate sales", "Property valuation", "Leasing", "Market analysis",
        "Property marketing", "Tenant relations", "Real estate negotiation",
        "Property inspections", "Transaction coordination",
    ),
    "Other": (
        "Communication", "Analytics", "Project management", "Problem solving", "Leadership",
        "Research", "Customer service", "Writing", "Planning", "Teamwork",
    ),
}

METRO_LOCATIONS = frozenset(
    {"Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Pune", "Chennai"}
)

EVIDENCE_UPLIFTS = {
    "portfolio": ("A portfolio or case studies", 0.025),
    "metrics": ("Measurable business impact", 0.025),
    "leadership": ("Leadership or project ownership", 0.02),
    "certifications": ("Relevant certifications", 0.01),
    "interview_readiness": ("Interview preparation", 0.015),
}


@dataclass(frozen=True)
class Estimate:
    low: float
    midpoint: float
    high: float


@dataclass(frozen=True)
class Improvement:
    title: str
    detail: str
    uplift: float


def skills_for_role(role: str) -> tuple[str, ...]:
    try:
        return ROLE_SKILLS[role]
    except KeyError as exc:
        raise ValueError(f"Unsupported role: {role}") from exc


def estimate_compensation(
    role: str,
    years_experience: int,
    location: str,
    skills: set[str] | frozenset[str],
    evidence: set[str] | frozenset[str],
) -> Estimate:
    """Estimate an indicative annual package in INR lakhs (LPA)."""
    if role not in ROLE_ANCHORS_LPA:
        raise ValueError(f"Unsupported role: {role}")
    if years_experience < 0:
        raise ValueError("Years of experience cannot be negative.")
    if evidence - EVIDENCE_UPLIFTS.keys():
        raise ValueError("Unsupported profile evidence.")

    role_skills = set(skills_for_role(role))
    relevant_skills = set(skills) & role_skills
    experience_factor = min(2.0, 0.65 + 0.09 * years_experience)
    location_factor = 1.05 if location in METRO_LOCATIONS else 1.0
    skills_factor = 1.0 + 0.02 * min(len(relevant_skills), 4)
    evidence_factor = 1.0 + sum(EVIDENCE_UPLIFTS[key][1] for key in evidence)

    midpoint = (
        ROLE_ANCHORS_LPA[role]
        * experience_factor
        * location_factor
        * skills_factor
        * evidence_factor
    )
    return Estimate(low=midpoint * 0.8, midpoint=midpoint, high=midpoint * 1.2)


def recommend_improvements(
    role: str,
    skills: set[str] | frozenset[str],
    evidence: set[str] | frozenset[str],
) -> list[Improvement]:
    """Return profile gaps and illustrative scenario contributions."""
    role_skills = skills_for_role(role)
    selected = set(skills) & set(role_skills)
    missing_skills = [skill for skill in role_skills if skill not in selected]
    recommendations: list[Improvement] = []

    if missing_skills:
        focus_skills = missing_skills[:4]
        recommendations.append(
            Improvement(
                title="Strengthen role-relevant skills",
                detail=f"Build and demonstrate: {', '.join(focus_skills)}.",
                uplift=0.025 * len(focus_skills),
            )
        )

    for key, (title, uplift) in EVIDENCE_UPLIFTS.items():
        if key not in evidence:
            details = {
                "portfolio": "Add 2-3 concise case studies with your contribution and outcome.",
                "metrics": "Quantify results with a baseline, action, and measurable outcome.",
                "leadership": "Show ownership of a project, initiative, or mentoring effort.",
                "certifications": "Consider a role-relevant credential only where employers value it.",
                "interview_readiness": "Practice role-specific interviews and communicate your impact.",
            }
            recommendations.append(Improvement(title, details[key], uplift))

    return recommendations


def estimate_after_improvements(
    current: Estimate, recommendations: list[Improvement]
) -> tuple[Estimate, float]:
    """Model the combined scenario, capped to avoid exaggerated projections."""
    uplift = min(0.25, sum(item.uplift for item in recommendations))
    midpoint = current.midpoint * (1.0 + uplift)
    projected = Estimate(low=midpoint * 0.8, midpoint=midpoint, high=midpoint * 1.2)
    return projected, uplift
