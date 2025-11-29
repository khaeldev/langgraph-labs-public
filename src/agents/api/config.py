from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Los nombres de los atributos DEBEN coincidir con los de las variables de entorno (no distingue mayúsculas/minúsculas)
    OPENAI_API_KEY: str = ""
    LANGSMITH_API_KEY: str = ""
    LANGCHAIN_TRACING_V2: str = "false"
    TAVILY_API_KEY: str = ""
    FAL_KEY: str = ""
    # Puedes definir valores por defecto si la variable no está en el .env
    # environment: str = "production"

    # Le decimos a Pydantic que cargue las variables desde un archivo .env
    # La codificación utf-8 es una buena práctica
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')

# Creamos una única instancia de la configuración que importaremos en el resto de la app
# Esto asegura que el archivo .env se lea una sola vez.
settings = Settings()