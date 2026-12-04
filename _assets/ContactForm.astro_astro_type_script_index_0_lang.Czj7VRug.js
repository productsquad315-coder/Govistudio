import{e as c}from"./enhance.IgaYXM81.js";import{o as i}from"./lifecycle.BS0id_Ot.js";import"./sound.CtTvamBj.js";import"./track.BOp_tytL.js";i(()=>{document.querySelectorAll("form[data-contact-form]").forEach(o=>{c(o,{id:"contact",trackEvent:"contact_submit"});const r=new URLSearchParams(location.search),a=r.get("thema"),e=r.get("workshop");if(a){const t=o.querySelector(`input[name="thema"][value="${CSS.escape(a)}"]`);t&&(t.checked=!0)}const n=o.querySelector('textarea[name="nachricht"]');if(e&&n&&!n.value){const t=document.documentElement.lang==="en",s={"Potenzial-Workshop":"potential workshop","Sichtbarkeits-Workshop":"visibility workshop","Conversion-Workshop":"conversion workshop","Strategie-Tag":"strategy day"};n.value=t?`We’re interested in the ${s[e]??e}.

`:`Wir interessieren uns für den ${e}.

`}})});
