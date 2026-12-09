"""Backend runtime configuration loaded from .env and environment variables."""

from __future__ import annotations

import os
import pathlib
from dataclasses import dataclass, field


def load_env_file(env_path: pathlib.Path = pathlib.Path(".env")) -> None:
    """Populate missing os.environ entries from a local .env file if present."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, val)


@dataclass(frozen=True)
class Settings:
    """Typed settings for database, JWT auth, evidence storage, and config paths."""

    database_url: str = "sqlite:///./storage/surveillance.db"
    jwt_secret_key: str = "change-me-local-demo-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expire_seconds: int = 28800

    demo_admin_username: str = "admin"
    demo_admin_password: str = "Admin@123"
    demo_admin_full_name: str = "Campus Administrator"

    cameras_config_path: pathlib.Path = pathlib.Path("config/cameras.yaml")
    rules_config_path: pathlib.Path = pathlib.Path("config/rules.yaml")
    inference_config_path: pathlib.Path = pathlib.Path("config/inference.yaml")
    keyframes_dir: pathlib.Path = pathlib.Path("storage/keyframes")
    clips_dir: pathlib.Path = pathlib.Path("storage/clips")
    clip_pre_roll_seconds: float = 3.0
    clip_post_roll_seconds: float = 5.0
    ingest_cooldown_seconds: float = 30.0
    auto_start_pipeline: bool = False
    pipeline_loop_video: bool = True
    cors_origins: list[str] = field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )


def get_settings(env_file: pathlib.Path | None = pathlib.Path(".env")) -> Settings:
    """Load settings from optional .env file and environment variables."""
    if env_file is not None:
        load_env_file(env_file)

    cors_raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    cors_origins = [origin.strip() for origin in cors_raw.split(",") if origin.strip()]

    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./storage/surveillance.db"),
        jwt_secret_key=os.getenv("JWT_SECRET_KEY", "change-me-local-demo-secret-key"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        jwt_expire_seconds=int(os.getenv("JWT_EXPIRE_SECONDS", "28800")),
        demo_admin_username=os.getenv("DEMO_ADMIN_USERNAME", "admin"),
        demo_admin_password=os.getenv("DEMO_ADMIN_PASSWORD", "Admin@123"),
        demo_admin_full_name=os.getenv("DEMO_ADMIN_FULL_NAME", "Campus Administrator"),
        cameras_config_path=pathlib.Path(os.getenv("CAMERAS_CONFIG_PATH", "config/cameras.yaml")),
        rules_config_path=pathlib.Path(os.getenv("RULES_CONFIG_PATH", "config/rules.yaml")),
        inference_config_path=pathlib.Path(os.getenv("INFERENCE_CONFIG_PATH", "config/inference.yaml")),
        keyframes_dir=pathlib.Path(os.getenv("KEYFRAMES_DIR", "storage/keyframes")),
        clips_dir=pathlib.Path(os.getenv("CLIPS_DIR", "storage/clips")),
        clip_pre_roll_seconds=float(os.getenv("CLIP_PRE_ROLL_SECONDS", "3.0")),
        clip_post_roll_seconds=float(os.getenv("CLIP_POST_ROLL_SECONDS", "5.0")),
        ingest_cooldown_seconds=float(os.getenv("INGEST_COOLDOWN_SECONDS", "30.0")),
        auto_start_pipeline=os.getenv("AUTO_START_PIPELINE", "false").lower() in ("1", "true", "yes"),
        pipeline_loop_video=os.getenv("PIPELINE_LOOP_VIDEO", "true").lower() in ("1", "true", "yes"),
        cors_origins=cors_origins,
    )
