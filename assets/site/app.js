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
const personnage=document.querySelector('#personnage');
const filtreDisponibles=document.querySelector('#filtre-disponibles');
const friseDebut=document.querySelector('#frise-debut');
const friseFin=document.querySelector('#frise-fin');
const friseSortie=document.querySelector('#frise-sortie');
const catalogueSortie=document.querySelector('.chips-sortie');
const ordreCatalogue=document.querySelector('#ordre-catalogue');
const chips=[...document.querySelectorAll('.chip')];
const selection={};
let ordreChronologique=1;
chips.forEach(chip=>{ if(chip.getAttribute('aria-pressed')==='true') selection[chip.dataset.filtre]=chip.dataset.valeur; });
document.querySelector('.frise-rail')?.removeAttribute('aria-hidden');

function normaliseRecherche(texte) {
  return (texte||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLocaleLowerCase('fr');
}
function formatAnnee(annee) {
  return annee < 0 ? `${Math.abs(annee)} av. J.-C.` : String(annee);
}
function bornesFrise() {
  let debut=Number(friseDebut?.value);
  let fin=Number(friseFin?.value);
  if(debut>fin) [debut,fin]=[fin,debut];
  return [debut,fin];
}
function cleDonnee(filtre) {
  return filtre.replace(/-(.)/g,(_,lettre)=>lettre.toUpperCase());
}
function facettesRetenues(element) {
  return Object.entries(selection).every(([filtre,valeur])=>!valeur||element.dataset[cleDonnee(filtre)]===valeur);
}
function correspondAuxFiltres(element,texte) {
  const q=normaliseRecherche(input?.value);
  const personnageRetenu=normaliseRecherche(personnage?.value);
  const [debut,fin]=bornesFrise();
  const annee=Number(element.dataset.anneeDivergence);
  const dansPeriode=!friseDebut || (annee>=debut && annee<=fin);
  const disponible=!filtreDisponibles?.checked || element.dataset.disponible==='true';
  const comprendPersonnage=!personnageRetenu||normaliseRecherche(element.dataset.personnages).includes(personnageRetenu);
  return normaliseRecherche(texte).includes(q) && comprendPersonnage && dansPeriode && disponible && facettesRetenues(element);
}
function appliqueFiltres() {
  if(friseSortie) {
    const [debut,fin]=bornesFrise();
    friseSortie.textContent=`${formatAnnee(debut)} — ${formatAnnee(fin)}`;
  }
  let visibles=0;
  document.querySelectorAll('.carte').forEach(carte=>{
    const retenue=correspondAuxFiltres(carte,carte.textContent);
    carte.hidden=!retenue;
    if(retenue) visibles++;
  });
  document.querySelectorAll('.classe').forEach(classe=>{
    const contientCarteVisible=classe.querySelector('.carte:not([hidden])');
    const estVide=classe.querySelector('.classe-vide');
    classe.hidden=!contientCarteVisible && (!estVide || Boolean(normaliseRecherche(input?.value)));
  });
  if(catalogueSortie) catalogueSortie.textContent=`${visibles} ${catalogueSortie.dataset.libelle||'scénario(s)'}`;
  appliqueFiltresCarte();
}
function compareCartes(a,b) {
  const ecart=Number(a.dataset.anneeDivergence)-Number(b.dataset.anneeDivergence);
  if(ecart) return ordreChronologique*ecart;
  return ordreChronologique*(Number(a.dataset.numero)-Number(b.dataset.numero));
}
function appliqueOrdreCatalogue() {
  if(!ordreCatalogue) return;
  const catalogue=document.querySelector('#catalogue');
  const classes=[...document.querySelectorAll('#catalogue .classe')];
  function premiereAnnee(classe) {
    const annees=[...classe.querySelectorAll('.carte')].map(carte=>Number(carte.dataset.anneeDivergence));
    return annees.length?Math.min(...annees):Infinity;
  }
  classes.forEach(classe=>{
    const grille=classe.querySelector('.grille');
    if(!grille) return;
    [...grille.querySelectorAll('.carte')].sort(compareCartes).forEach(carte=>grille.append(carte));
  });
  classes.sort((a,b)=>{
    const ecart=premiereAnnee(a)-premiereAnnee(b);
    return Number.isFinite(ecart)?ordreChronologique*ecart:0;
  }).forEach(classe=>catalogue.append(classe));
  ordreCatalogue.setAttribute('aria-pressed',String(ordreChronologique===-1));
  ordreCatalogue.textContent=ordreChronologique===1
    ?'Divergences : anciennes d’abord'
    :'Divergences : récentes d’abord';
}
function appliqueFiltresCarte() {
  document.querySelectorAll('.repere-carte').forEach(repere=>{
    repere.hidden=!correspondAuxFiltres(repere,repere.dataset.recherche);
  });
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltres));
personnage?.addEventListener('input',appliqueFiltres);
personnage?.addEventListener('search',appliqueFiltres);
filtreDisponibles?.addEventListener('change',appliqueFiltres);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltres));
document.querySelectorAll('.repere-frise').forEach(repere=>repere.addEventListener('click',()=>{
  friseDebut.value=repere.dataset.annee;
  friseFin.value=repere.dataset.annee;
  appliqueFiltres();
}));
chips.forEach(chip=>chip.addEventListener('click',()=>{
  const filtre=chip.dataset.filtre;
  selection[filtre]=chip.dataset.valeur;
  chips.filter(candidat=>candidat.dataset.filtre===filtre)
    .forEach(candidat=>candidat.setAttribute('aria-pressed',String(candidat===chip)));
  appliqueFiltres();
}));
ordreCatalogue?.addEventListener('click',()=>{
  ordreChronologique*=-1;
  appliqueOrdreCatalogue();
});
appliqueOrdreCatalogue();
if(document.querySelector('.carte')||document.querySelector('.repere-carte')) appliqueFiltres();

const boutonTirage=document.querySelector('#tirage-aleatoire');
const resultatTirage=document.querySelector('#tirage-resultat');
boutonTirage?.addEventListener('click',()=>{
  const cartes=[...document.querySelectorAll('.carte')];
  if(!cartes.length||!resultatTirage) return;
  const carte=cartes[Math.floor(Math.random()*cartes.length)];
  const jaquette=carte.dataset.jaquette;
  resultatTirage.href=carte.getAttribute('href');
  resultatTirage.querySelector('.tirage-numero').textContent=`Scénario ${carte.dataset.numero}`;
  resultatTirage.querySelector('.tirage-titre').textContent=carte.querySelector('.carte-titre').textContent;
  resultatTirage.querySelector('.tirage-vignette').style.backgroundImage=jaquette?`url("${jaquette}")`:'';
  resultatTirage.hidden=false;
});

document.querySelectorAll('.sommaire-bascule').forEach(bouton=>{
  const liens=document.getElementById(bouton.getAttribute('aria-controls'));
  bouton.addEventListener('click',()=>{
    const ouvert=bouton.getAttribute('aria-expanded')!=='true';
    bouton.setAttribute('aria-expanded',String(ouvert));
    bouton.querySelector('span').textContent=ouvert?'−':'+';
    if(liens) liens.hidden=!ouvert;
  });
});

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

document.querySelectorAll('.carrousel-canon').forEach(carrousel=>{
  const piste=carrousel.querySelector('.carrousel-piste');
  const diapositives=[...carrousel.querySelectorAll('.canon-diapositive')];
  const precedent=carrousel.querySelector('[data-carrousel-precedent]');
  const suivant=carrousel.querySelector('[data-carrousel-suivant]');
  const position=carrousel.querySelector('.carrousel-position');
  if(!piste||!precedent||!suivant||!position||!diapositives.length) return;
  let index=0;
  function actualise(nouvelIndex,defile=false) {
    index=Math.max(0,Math.min(nouvelIndex,diapositives.length-1));
    precedent.disabled=index===0;
    suivant.disabled=index===diapositives.length-1;
    position.textContent=`${index+1} / ${diapositives.length}`;
    if(defile) piste.scrollTo({left:diapositives[index].offsetLeft,behavior:'smooth'});
  }
  precedent.addEventListener('click',()=>actualise(index-1,true));
  suivant.addEventListener('click',()=>actualise(index+1,true));
  piste.addEventListener('scroll',()=>{
    const prochain=diapositives.reduce((meilleur,diapositive,candidat)=>
      Math.abs(diapositive.offsetLeft-piste.scrollLeft)<Math.abs(diapositives[meilleur].offsetLeft-piste.scrollLeft)
        ?candidat:meilleur,0);
    actualise(prochain);
  },{passive:true});
  actualise(0);
});

async function copieTexte(zone, bouton, libelle) {
  try { await navigator.clipboard.writeText(zone.value); }
  catch { zone.select(); document.execCommand('copy'); }
  bouton.textContent='Prompt copié';
  setTimeout(()=>{ bouton.textContent=libelle; },1800);
}

document.querySelectorAll('.copier-prompt').forEach(bouton=>{
  const libelle=bouton.textContent;
  bouton.addEventListener('click',()=>{
    const zone=(bouton.closest('.prompt-outil')||document).querySelector('.prompt-texte');
    if(zone) copieTexte(zone, bouton, libelle);
  });
});
