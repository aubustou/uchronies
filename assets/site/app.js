const boutonTheme=document.querySelector('.theme-toggle');
function appliqueTheme() {
  const clair=document.documentElement.dataset.theme==='clair';
  boutonTheme?.setAttribute('aria-pressed',String(clair));
  if(boutonTheme) boutonTheme.textContent=clair?'Passer au mode sombre':'Passer au mode clair';
}
appliqueTheme();
boutonTheme?.addEventListener('click',()=>{
  const clair=document.documentElement.dataset.theme!=='clair';
  document.documentElement.dataset.theme=clair?'clair':'';
  try { localStorage.setItem('theme',clair?'clair':'sombre'); } catch {}
  appliqueTheme();
});

const input=document.querySelector('#recherche');
const filtreDisponibles=document.querySelector('#filtre-disponibles');
const friseDebut=document.querySelector('#frise-debut');
const friseFin=document.querySelector('#frise-fin');
const friseSortie=document.querySelector('#frise-sortie');
document.querySelector('.frise-rail')?.removeAttribute('aria-hidden');
function normaliseRecherche(texte) {
  return (texte||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase('fr');
}
function appliqueFiltres() {
  const q=normaliseRecherche(input?.value);
  let debut=Number(friseDebut?.value);
  let fin=Number(friseFin?.value);
  if(debut>fin) [debut,fin]=[fin,debut];
  if(friseSortie) friseSortie.textContent=`${formatAnnee(debut)} — ${formatAnnee(fin)}`;
  document.querySelectorAll('.carte').forEach(carte=>{
    const correspond=normaliseRecherche(carte.textContent).includes(q);
    const dansPeriode=!friseDebut || (Number(carte.dataset.anneeDivergence)>=debut && Number(carte.dataset.anneeDivergence)<=fin);
    const disponible=!filtreDisponibles?.checked || carte.dataset.disponible==='true';
    carte.hidden=!(correspond && dansPeriode && disponible);
  });
  document.querySelectorAll('.classe').forEach(classe=>{
    const contientCarteVisible=classe.querySelector('.carte:not([hidden])');
    const estVide=classe.querySelector('.classe-vide');
    classe.hidden=!contientCarteVisible && (!estVide || Boolean(q));
  });
}
function formatAnnee(annee) {
  return annee < 0 ? `${Math.abs(annee)} av. J.-C.` : String(annee);
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltres));
filtreDisponibles?.addEventListener('change',appliqueFiltres);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltres));
document.querySelectorAll('.repere-frise').forEach(repere=>repere.addEventListener('click',()=>{
  const annee=repere.dataset.annee;
  friseDebut.value=annee;
  friseFin.value=annee;
  appliqueFiltres();
}));
appliqueFiltres();

document.querySelectorAll('.onglets-scenarios').forEach(groupe=>{
  const boutons=[...groupe.querySelectorAll('[role="tab"]')];
  function active(bouton) {
    boutons.forEach(candidat=>{
      const estActif=candidat===bouton;
      candidat.setAttribute('aria-selected',String(estActif));
      candidat.tabIndex=estActif?0:-1;
      document.getElementById(candidat.getAttribute('aria-controls')).hidden=!estActif;
    });
  }
  boutons.forEach((bouton,index)=>{
    bouton.addEventListener('click',()=>active(bouton));
    bouton.addEventListener('keydown',evenement=>{
      let prochain=index;
      if(evenement.key==='ArrowRight') prochain=(index+1)%boutons.length;
      else if(evenement.key==='ArrowLeft') prochain=(index-1+boutons.length)%boutons.length;
      else if(evenement.key==='Home') prochain=0;
      else if(evenement.key==='End') prochain=boutons.length-1;
      else return;
      evenement.preventDefault();
      boutons[prochain].focus();
      active(boutons[prochain]);
    });
  });
});

function appliqueFiltresCarte() {
  const q=normaliseRecherche(input?.value);
  let debut=Number(friseDebut?.value);
  let fin=Number(friseFin?.value);
  if(debut>fin) [debut,fin]=[fin,debut];
  document.querySelectorAll('.repere-carte').forEach(repere=>{
    const correspond=normaliseRecherche(repere.dataset.recherche).includes(q);
    const dansPeriode=!friseDebut || (Number(repere.dataset.anneeDivergence)>=debut && Number(repere.dataset.anneeDivergence)<=fin);
    const disponible=!filtreDisponibles?.checked || repere.dataset.disponible==='true';
    repere.hidden=!(correspond && dansPeriode && disponible);
  });
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltresCarte));
filtreDisponibles?.addEventListener('change',appliqueFiltresCarte);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltresCarte));
appliqueFiltresCarte();
