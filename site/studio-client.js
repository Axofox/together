// One Supabase client for the Studio (sign-in and saving the island draft).
import {createClient} from './vendor/supabase.js'
import {SUPABASE_URL,SUPABASE_KEY} from './net.js'
export const client=createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{
 storageKey:'together.studio.auth.v1',storage:sessionStorage,
 persistSession:true,autoRefreshToken:true,detectSessionInUrl:false
}})
