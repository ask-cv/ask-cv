from app.models import Profile

# Вымышленный профиль используется и на главной странице, и в GET /profile.
SAMPLE_PROFILE = Profile(
    name="Alesia Example",
    summary="Junior Python developer.",
    skills=["Python", "Git"],
    projects=["CV profile"],
)
