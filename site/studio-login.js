import {createClient} from './vendor/supabase.js'
import {SUPABASE_URL,SUPABASE_KEY} from './net.js'

const client=createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{
 storageKey:'together.studio.auth.v1',storage:sessionStorage,
 persistSession:true,autoRefreshToken:true,detectSessionInUrl:false
}})
const form=document.querySelector('#studioLogin')
const msg=form.querySelector('output'),submit=form.querySelector('button')
let activeId=null,checking=false
function message(text){
 msg.textContent=text
 submit.disabled=false
}
async function allowed(){
 const {data:{user},error}=await client.auth.getUser()
 if(error||!user?.email_confirmed_at)return false
 const result=await client.from('studio_developers').select('user_id').eq('user_id',user.id).maybeSingle()
 if(result.error)throw result.error
 return result.data?.user_id===user.id?user.id:false
}
async function logout(){
 activeId=null
 try{await client.auth.signOut({scope:'local'})}finally{
  sessionStorage.removeItem('together.studio.auth.v1')
  location.reload()
 }
}
async function openStudio(){
 const id=await allowed()
 if(!id){
  await client.auth.signOut({scope:'local'})
  message('This account does not have developer access.')
  return
 }
 activeId=id
 form.reset()
 form.parentElement.hidden=true
 document.body.classList.remove('locked')
 const exit=document.createElement('button')
 exit.textContent='Sign out';exit.id='signOut';exit.onclick=logout
 document.querySelector('#tools').append(exit)
 const verify=async()=>{
  if(checking||!activeId||document.hidden)return
  checking=true
  try{if(await allowed()!==activeId)await logout()}
  catch{document.querySelector('#note').hidden=false;document.querySelector('#note').textContent='Offline • Draft remains local. Access will be checked when online.'}
  finally{checking=false}
 }
 window.addEventListener('online',verify)
 document.addEventListener('visibilitychange',verify)
 setInterval(verify,60000)
 client.auth.onAuthStateChange((event,session)=>{
  if(activeId&&(event==='SIGNED_OUT'||session?.user?.id!==activeId))location.reload()
 })
 try{await import('./editor.js')}catch{
  const note=document.querySelector('#note')
  note.hidden=false;note.textContent='Studio could not load. Check WebGL and your connection, then reload.'
 }
}
form.onsubmit=async e=>{
 e.preventDefault()
 if(submit.disabled)return
 submit.disabled=true;msg.textContent='Checking developer access…'
 const email=form.elements.email.value.trim(),password=form.elements.password.value
 form.elements.password.value=''
 try{
  const {error}=await client.auth.signInWithPassword({email,password})
  if(error){message('Sign-in failed. Check your email and password or try again later.');return}
  await openStudio()
 }catch{message('Could not verify developer access. Check your connection and try again.')}
}
try{
 if(!window.isSecureContext)msg.textContent='Use HTTPS to sign in.'
 else if((await client.auth.getSession()).data.session)await openStudio()
 else message('Use your confirmed developer account.')
}catch{message('Unable to verify your session. Sign in again.')}

