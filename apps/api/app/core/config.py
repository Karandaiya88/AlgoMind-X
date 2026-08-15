from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Central app configuration, loaded from environment variables.
    See .env.example at the repo root. Never hardcode secrets here — Rules.md Section 6.
    """

    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "postgresql://algomind:algomind@localhost:5432/algomind_x"
    JWT_SECRET: str = "change-me"
    JWT_ACCESS_EXPIRY_MINUTES: int = 15
    JWT_REFRESH_EXPIRY_DAYS: int = 7
    FRONTEND_URL: str = "http://localhost:3000"
    # Comma-separated additional origins (e.g. Vercel preview deploy URLs)
    # allowed on top of FRONTEND_URL. Empty by default — set in production
    # only if preview deployments need API access too.
    EXTRA_CORS_ORIGINS: str = ""

    @property
    def cors_origins(self) -> list[str]:
        origins = [self.FRONTEND_URL]
        if self.EXTRA_CORS_ORIGINS:
            origins += [o.strip() for o in self.EXTRA_CORS_ORIGINS.split(",") if o.strip()]
        return origins

    class Config:
        env_file = "../../.env"
        extra = "ignore"


settings = Settings()
