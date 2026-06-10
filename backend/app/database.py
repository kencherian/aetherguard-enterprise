from supabase import create_client, Client
from app.config import settings

# Instantiate direct secure server-side client connection wrapper
# We use the service role key to allow the backend engine full logging access
supabase_client: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)