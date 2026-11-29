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
const criteresCatalogue=[...document.querySelectorAll('[data-critere-catalogue]')];
const chips=[...document.querySelectorAll('.chip[data-filtre]')];
const selection={};
const ordresCatalogue=['ancien','recent','aleatoire'];
let ordreCatalogueActif='ancien';
let critereCatalogueActif='divergence';
chips.forEach(chip=>{ if(chip.getAttribute('aria-pressed')==='true') selection[chip.dataset.filtre]=chip.dataset.valeur; });
document.querySelector('.frise-rail')?.removeAttribute('aria-hidden');

function normaliseRecherche(texte) {
  return (texte||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLocaleLowerCase('fr');
}
function formatAnnee(annee) {
  return annee < 0 ? `${Math.abs(annee)} av. J.-C.` : String(annee);
}
function parametresFrise() {
  return {
    anneeMin:Number(friseDebut?.dataset.anneeMin),
    anneeMax:Number(friseDebut?.dataset.anneeMax),
    anneePivot:Number(friseDebut?.dataset.anneePivot),
    partPasse:Number(friseDebut?.dataset.partPasse),
  };
}
function positionVersAnneeFrise(position) {
  const {anneeMin,anneeMax,anneePivot,partPasse}=parametresFrise();
  if(!Number.isFinite(anneeMin)||!Number.isFinite(anneeMax)||anneeMin===anneeMax) return anneeMin;
  const positionBornee=Math.max(0,Math.min(100,Number(position)));
  const unite=100;
  if(positionBornee<=partPasse&&anneePivot>anneeMin&&partPasse>0) {
    const amplitude=Math.log1p((anneePivot-anneeMin)/unite);
    return Math.round(anneePivot-unite*Math.expm1((1-positionBornee/partPasse)*amplitude));
  }
  if(anneePivot<anneeMax&&partPasse<100) {
    const amplitude=Math.log1p((anneeMax-anneePivot)/unite);
    return Math.round(anneePivot+unite*Math.expm1((positionBornee-partPasse)/(100-partPasse)*amplitude));
  }
  return anneePivot;
}
function actualiseValeurAccessibleFrise() {
  [friseDebut,friseFin].forEach(controle=>{
    if(controle) controle.setAttribute('aria-valuetext',formatAnnee(positionVersAnneeFrise(controle.value)));
  });
}
function bornesFrise() {
  let debut=positionVersAnneeFrise(friseDebut?.value);
  let fin=positionVersAnneeFrise(friseFin?.value);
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
  actualiseValeurAccessibleFrise();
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
function valeurTriCarte(carte) {
  return critereCatalogueActif==='ajout' ? carte.dataset.dateAjout||'0000-00-00' : Number(carte.dataset.anneeDivergence);
}
function compareValeursTri(a,b) {
  return critereCatalogueActif==='ajout' ? String(a).localeCompare(String(b),'fr') : Number(a)-Number(b);
}
function cleNumeroCarte(carte) {
  const [classe,rang]=String(carte.dataset.numero||'').split('-').map(Number);
  return [classe||0,rang||0];
}
function compareCartes(a,b,ordreChronologique) {
  const ecart=compareValeursTri(valeurTriCarte(a),valeurTriCarte(b));
  if(ecart) return ordreChronologique*ecart;
  const [classeA,rangA]=cleNumeroCarte(a),[classeB,rangB]=cleNumeroCarte(b);
  return ordreChronologique*((classeA-classeB)||(rangA-rangB));
}
function melange(elements) {
  const elementsMelanges=[...elements];
  for(let index=elementsMelanges.length-1;index>0;index--) {
    const autreIndex=Math.floor(Math.random()*(index+1));
    [elementsMelanges[index],elementsMelanges[autreIndex]]=[elementsMelanges[autreIndex],elementsMelanges[index]];
  }
  return elementsMelanges;
}
function appliqueOrdreCatalogue() {
  if(!ordreCatalogue) return;
  const ordreChronologique=ordreCatalogueActif==='ancien'?1:-1;
  document.querySelectorAll('#catalogue .classe').forEach(classe=>{
    const grille=classe.querySelector('.grille');
    if(!grille) return;
    const cartes=[...grille.querySelectorAll('.carte')];
    const cartesTriees=ordreCatalogueActif==='aleatoire'
      ?melange(cartes)
      :cartes.sort((a,b)=>compareCartes(a,b,ordreChronologique));
    cartesTriees.forEach(carte=>grille.append(carte));
  });
  const libelles={
    divergence:{
      ancien:'Divergences : anciennes d’abord',
      recent:'Divergences : récentes d’abord',
      aleatoire:'Divergences : aléatoires',
    },
    ajout:{
      ancien:'Ajouts : plus anciens d’abord',
      recent:'Ajouts : plus récents d’abord',
      aleatoire:'Ajouts : aléatoires',
    },
  };
  ordreCatalogue.setAttribute('aria-pressed',String(ordreCatalogueActif!=='ancien'));
  ordreCatalogue.textContent=libelles[critereCatalogueActif][ordreCatalogueActif];
  criteresCatalogue.forEach(critere=>{
    critere.setAttribute('aria-pressed',String(critere.dataset.critereCatalogue===critereCatalogueActif));
  });
}
function construitCarteDivergences() {
  const cadre=document.querySelector('#carte-divergences');
  const reperes=[...document.querySelectorAll('.repere-carte')];
  if(!cadre||!reperes.length||typeof L==='undefined') { cadre?.setAttribute('hidden',''); return null; }
  const carte=L.map(cadre,{scrollWheelZoom:false,worldCopyJump:true}).setView([28,8],2);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
    maxZoom:18,
    attribution:'&copy; les contributeurs d’<a href="https://www.openstreetmap.org/copyright" rel="noopener noreferrer" target="_blank">OpenStreetMap</a>',
  }).addTo(carte);
  const marqueurs=reperes.map(repere=>{
    const marqueur=L.marker([Number(repere.dataset.latitude),Number(repere.dataset.longitude)],{
      icon:L.divIcon({className:'repere-marqueur',iconSize:[12,12]}),
      title:repere.textContent,
    });
    marqueur.bindPopup(`<a href="${repere.getAttribute('href')}">${repere.innerHTML}</a>`);
    return {repere,marqueur};
  });
  document.querySelector('#index-lieux')?.setAttribute('hidden','');
  return {carte,marqueurs};
}
const carteDivergences=construitCarteDivergences();
function appliqueFiltresCarte() {
  if(!carteDivergences) {
    document.querySelectorAll('.repere-carte').forEach(repere=>{
      (repere.closest('li')||repere).hidden=!correspondAuxFiltres(repere,repere.dataset.recherche);
    });
    return;
  }
  carteDivergences.marqueurs.forEach(({repere,marqueur})=>{
    if(correspondAuxFiltres(repere,repere.dataset.recherche)) marqueur.addTo(carteDivergences.carte);
    else marqueur.remove();
  });
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltres));
personnage?.addEventListener('input',appliqueFiltres);
personnage?.addEventListener('search',appliqueFiltres);
filtreDisponibles?.addEventListener('change',appliqueFiltres);
[friseDebut,friseFin].forEach(controle=>controle?.addEventListener('input',appliqueFiltres));
document.querySelectorAll('.repere-frise').forEach(repere=>repere.addEventListener('click',()=>{
  friseDebut.value=repere.dataset.position;
  friseFin.value=repere.dataset.position;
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
  const index=ordresCatalogue.indexOf(ordreCatalogueActif);
  ordreCatalogueActif=ordresCatalogue[(index+1)%ordresCatalogue.length];
  appliqueOrdreCatalogue();
});
criteresCatalogue.forEach(critere=>critere.addEventListener('click',()=>{
  critereCatalogueActif=critere.dataset.critereCatalogue;
  ordreCatalogueActif='ancien';
  appliqueOrdreCatalogue();
}));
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
  for(let index=diapositives.length-1;index>0;index--){
    const aleatoire=Math.floor(Math.random()*(index+1));
    [diapositives[index],diapositives[aleatoire]]=[diapositives[aleatoire],diapositives[index]];
  }
  piste.append(...diapositives);
  piste.scrollLeft=0;
  let index=0;
  function positionDansPiste(diapositive) {
    return diapositive.getBoundingClientRect().left-piste.getBoundingClientRect().left+piste.scrollLeft;
  }
  function actualise(nouvelIndex,defile=false) {
    index=Math.max(0,Math.min(nouvelIndex,diapositives.length-1));
    precedent.disabled=index===0;
    suivant.disabled=index===diapositives.length-1;
    position.textContent=`${index+1} / ${diapositives.length}`;
    if(defile) piste.scrollTo({left:positionDansPiste(diapositives[index]),behavior:'smooth'});
  }
  precedent.addEventListener('click',()=>actualise(index-1,true));
  suivant.addEventListener('click',()=>actualise(index+1,true));
  piste.addEventListener('scroll',()=>{
    const prochain=diapositives.reduce((meilleur,diapositive,candidat)=>
      Math.abs(positionDansPiste(diapositive)-piste.scrollLeft)<Math.abs(positionDansPiste(diapositives[meilleur])-piste.scrollLeft)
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

const introJaquette=document.querySelector('.jaquette-intro');
if(introJaquette&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  const revele=()=>{ introJaquette.dataset.etat='joue'; };
  const efface=()=>{ delete introJaquette.dataset.etat; };
  introJaquette.muted=true;
  introJaquette.addEventListener('playing',revele);
  introJaquette.addEventListener('ended',efface);
  introJaquette.addEventListener('error',efface);
  const lecture=introJaquette.play();
  if(lecture&&lecture.catch) lecture.catch(efface);
}

// L'index des personnages se classe par nom ou par nombre d'apparitions. Les
// sections par initiale restent le DOM de référence : le classement par
// apparitions regroupe les cartes dans la première d'entre elles, et la CSS
// masque les intitulés de lettre qui n'ont plus de sens.
const indexPersonnages=document.querySelector('#index-personnages');
if(indexPersonnages) {
  const grilles=[...indexPersonnages.querySelectorAll('.classe .grille')];
  const cartesInitiales=[...indexPersonnages.querySelectorAll('.carte-personnage')];
  cartesInitiales.forEach((carte,rang)=>{
    carte.dataset.rangAlphabetique=String(rang);
    carte.dataset.grilleOrigine=String(grilles.indexOf(carte.closest('.grille')));
  });
  function classePersonnages(ordre) {
    indexPersonnages.classList.toggle('ordre-apparitions',ordre==='apparitions');
    if(ordre==='apparitions') {
      [...cartesInitiales]
        .sort((a,b)=>Number(b.dataset.apparitions)-Number(a.dataset.apparitions)
          ||Number(a.dataset.rangAlphabetique)-Number(b.dataset.rangAlphabetique))
        .forEach(carte=>grilles[0].append(carte));
    } else {
      cartesInitiales.forEach(carte=>grilles[Number(carte.dataset.grilleOrigine)].append(carte));
    }
    document.querySelectorAll('[data-ordre-personnages]').forEach(puce=>{
      puce.setAttribute('aria-pressed',String(puce.dataset.ordrePersonnages===ordre));
    });
    appliqueFiltres();
  }
  document.querySelectorAll('[data-ordre-personnages]').forEach(puce=>{
    puce.addEventListener('click',()=>classePersonnages(puce.dataset.ordrePersonnages));
  });
}

// L'index des entités offre le même classement que celui des personnages.
const indexEntites=document.querySelector('#index-entites');
if(indexEntites) {
  const grilles=[...indexEntites.querySelectorAll('.classe .grille')];
  const cartesInitiales=[...indexEntites.querySelectorAll('.carte-entite')];
  cartesInitiales.forEach((carte,rang)=>{
    carte.dataset.rangAlphabetique=String(rang);
    carte.dataset.grilleOrigine=String(grilles.indexOf(carte.closest('.grille')));
  });
  function classeEntites(ordre) {
    indexEntites.classList.toggle('ordre-apparitions',ordre==='apparitions');
    if(ordre==='apparitions') {
      [...cartesInitiales]
        .sort((a,b)=>Number(b.dataset.apparitions)-Number(a.dataset.apparitions)
          ||Number(a.dataset.rangAlphabetique)-Number(b.dataset.rangAlphabetique))
        .forEach(carte=>grilles[0].append(carte));
    } else {
      cartesInitiales.forEach(carte=>grilles[Number(carte.dataset.grilleOrigine)].append(carte));
    }
    document.querySelectorAll('[data-ordre-entites]').forEach(puce=>{
      puce.setAttribute('aria-pressed',String(puce.dataset.ordreEntites===ordre));
    });
    appliqueFiltres();
  }
  document.querySelectorAll('[data-ordre-entites]').forEach(puce=>{
    puce.addEventListener('click',()=>classeEntites(puce.dataset.ordreEntites));
  });
}
