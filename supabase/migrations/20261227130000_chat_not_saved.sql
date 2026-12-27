-- Tina, 2026-12-27: no need to save chat messages. Chat only goes to the friends who are on the island at that moment (the live channel),
-- so the history since your last login (20261222140000_chat_history.sql, 20261223010000_chat_since_login_only.sql) goes away with everything it kept.
-- The table logins was only there for that history. A game page that is still open from before keeps chatting: it does not need these functions.
drop function public.save_chat(text, text, text);
drop function public.chat_since_login(text, text);
drop function island_private.tidy_chat();
drop table island_private.chat;
drop table island_private.logins;
