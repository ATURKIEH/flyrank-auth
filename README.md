# Supabase Auth API

A FastAPI backend implementing authentication with Supabase Auth as the Identity Provider — sign up, log in, log out, and token-protected routes.

## What this is

This API demonstrates a secure authentication flow without implementing any cryptography or password handling directly. Supabase Auth manages user accounts, hashes passwords, and issues signed JWTs. This server's job is limited to:

- Forwarding signup/login credentials to Supabase
- Verifying JWTs on protected routes via Supabase's `get_user`
- Guarding routes with a single reusable dependency