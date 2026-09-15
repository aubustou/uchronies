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
  const scenariosCarte=appliqueFiltresCarte();
  const retenus=document.querySelector('.carte')?visibles:scenariosCarte;
  if(catalogueSortie) catalogueSortie.textContent=`${retenus} ${catalogueSortie.dataset.libelle||'scénario(s)'}`;
}
function valeurTriCarte(carte) {
  return critereCatalogueActif==='ajout' ? carte.dataset.dateAjout||'0000-00-00' : Number(carte.dataset.anneeDivergence);
}
function compareValeursTri(a,b) {
  return critereCatalogueActif==='ajout' ? String(a).localeCompare(String(b),'fr') : Number(a)-Number(b);
}
function compareCartes(a,b,ordreChronologique) {
  const ecart=compareValeursTri(valeurTriCarte(a),valeurTriCarte(b));
  if(ecart) return ordreChronologique*ecart;
  return ordreChronologique*(Number(a.dataset.numero)-Number(b.dataset.numero));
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
  const catalogue=document.querySelector('#catalogue');
  const classes=[...document.querySelectorAll('#catalogue .classe')];
  function premiereValeur(classe) {
    const valeurs=[...classe.querySelectorAll('.carte')].map(valeurTriCarte);
    if(!valeurs.length) return critereCatalogueActif==='ajout'?'9999-99-99':Infinity;
    return valeurs.sort(compareValeursTri)[0];
  }
  const ordreChronologique=ordreCatalogueActif==='ancien'?1:-1;
  classes.forEach(classe=>{
    const grille=classe.querySelector('.grille');
    if(!grille) return;
    const cartes=[...grille.querySelectorAll('.carte')];
    const cartesTriees=ordreCatalogueActif==='aleatoire'
      ?melange(cartes)
      :cartes.sort((a,b)=>compareCartes(a,b,ordreChronologique));
    cartesTriees.forEach(carte=>grille.append(carte));
  });
  const classesTriees=ordreCatalogueActif==='aleatoire'
    ?melange(classes)
    :classes.sort((a,b)=>{
      const ecart=compareValeursTri(premiereValeur(a),premiereValeur(b));
      return Number.isFinite(ecart)?ordreChronologique*ecart:0;
    });
  classesTriees.forEach(classe=>catalogue.append(classe));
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
function appliqueFiltresCarte() {
  const scenarios=new Set();
  document.querySelectorAll('.repere-carte').forEach(repere=>{
    repere.hidden=!correspondAuxFiltres(repere,repere.dataset.recherche);
    if(!repere.hidden) scenarios.add(repere.dataset.slug);
  });
  document.querySelectorAll('.lieu-entree').forEach(entree=>{
    entree.hidden=!correspondAuxFiltres(entree,entree.dataset.recherche);
  });
  return scenarios.size;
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

// Carte zoomable : la scène porte la projection et ses repères, contre-zoomés
// pour garder leur taille à l'écran quel que soit le grossissement.
document.querySelectorAll('[data-carte-zoomable]').forEach(cadre=>{
  const scene=cadre.querySelector('.mappemonde-scene');
  const echelle=cadre.querySelector('.mappemonde-echelle');
  const ZOOM_MIN=1, ZOOM_MAX=16;
  let zoom=1, decalageX=0, decalageY=0;
  // Le 1:110m intégré porte la vue d'ensemble ; les fonds détaillés, trop lourds
  // pour la page, sont récupérés au premier grossissement qui les rend utiles.
  const fonds=cadre.querySelector('.mappemonde-fonds');
  const detailles=[
    {echelle:'50m',seuil:3,url:cadre.dataset.fond50m},
    {echelle:'10m',seuil:8,url:cadre.dataset.fond10m},
  ].filter(fond=>fond.url);
  const charges=new Map();
  let fondAffiche='110m';
  function affiche(element,visible) {
    // `hidden` n'existe pas sur un élément SVG : il faut poser l'attribut.
    if(visible) element.removeAttribute('hidden'); else element.setAttribute('hidden','');
  }
  function fondAttendu() {
    const disponibles=detailles.filter(fond=>zoom>=fond.seuil&&charges.get(fond.echelle));
    return disponibles.length?disponibles[disponibles.length-1].echelle:null;
  }
  function montreFond(echelleFond) {
    fondAffiche=echelleFond||'110m';
    affiche(fonds.querySelector('svg.fond-mappemonde:not([data-echelle])'),!echelleFond);
    charges.forEach((element,cle)=>{ if(element) affiche(element,cle===echelleFond); });
  }
  async function chargeFonds() {
    for(const fond of detailles) {
      if(zoom<fond.seuil||charges.has(fond.echelle)) continue;
      charges.set(fond.echelle,null);
      try {
        const reponse=await fetch(fond.url);
        if(!reponse.ok) throw new Error(reponse.status);
        const contenu=document.createElement('div');
        contenu.innerHTML=await reponse.text();
        const image=contenu.querySelector('svg');
        if(!image) throw new Error('fond illisible');
        image.dataset.echelle=fond.echelle;
        image.setAttribute('hidden','');
        fonds.append(image);
        charges.set(fond.echelle,image);
      } catch {
        // Fond indisponible (page ouverte en local, réseau coupé) : le 1:110m suffit.
        charges.delete(fond.echelle);
        detailles.splice(detailles.indexOf(fond),1);
        continue;
      }
      if(fondAttendu()!==fondAffiche) montreFond(fondAttendu());
    }
  }
  function applique() {
    const largeur=cadre.clientWidth, hauteur=cadre.clientHeight;
    decalageX=Math.min(0,Math.max(largeur-largeur*zoom,decalageX));
    decalageY=Math.min(0,Math.max(hauteur-hauteur*zoom,decalageY));
    scene.style.transform=`translate(${decalageX}px,${decalageY}px) scale(${zoom})`;
    cadre.style.setProperty('--contre-zoom',String(1/zoom));
    if(echelle) echelle.textContent=`×${zoom<10?zoom.toFixed(1).replace(/\.0$/,''):Math.round(zoom)}`;
    if(fondAttendu()!==fondAffiche) montreFond(fondAttendu());
    if(detailles.some(fond=>zoom>=fond.seuil&&!charges.has(fond.echelle))) chargeFonds();
  }
  function zoomeVers(cible,pointX,pointY) {
    const nouveau=Math.min(ZOOM_MAX,Math.max(ZOOM_MIN,cible));
    const facteur=nouveau/zoom;
    decalageX=pointX-(pointX-decalageX)*facteur;
    decalageY=pointY-(pointY-decalageY)*facteur;
    zoom=nouveau;
    applique();
  }
  function centreSur(fractionX,fractionY,cible) {
    zoom=Math.min(ZOOM_MAX,Math.max(ZOOM_MIN,cible));
    decalageX=cadre.clientWidth/2-fractionX*cadre.clientWidth*zoom;
    decalageY=cadre.clientHeight/2-fractionY*cadre.clientHeight*zoom;
    applique();
  }
  function centreDuCadre() {
    return [cadre.clientWidth/2,cadre.clientHeight/2];
  }
  function surligne(slug,fractionX) {
    cadre.querySelectorAll('.repere-carte').forEach(repere=>{
      repere.classList.toggle('repere-vise',repere.dataset.slug===slug&&repere.dataset.x===fractionX);
    });
  }
  cadre.addEventListener('wheel',evenement=>{
    evenement.preventDefault();
    const pas=evenement.deltaMode===1?16:evenement.deltaMode===2?cadre.clientHeight:1;
    const boite=cadre.getBoundingClientRect();
    zoomeVers(zoom*Math.exp(-evenement.deltaY*pas*0.0016),evenement.clientX-boite.left,evenement.clientY-boite.top);
  },{passive:false});
  cadre.addEventListener('dblclick',evenement=>{
    if(evenement.target.closest('.repere-carte,.mappemonde-commandes')) return;
    const boite=cadre.getBoundingClientRect();
    zoomeVers(zoom*2,evenement.clientX-boite.left,evenement.clientY-boite.top);
  });
  // Un pointeur déplace la carte, deux pointeurs la pincent ; le clic qui suit
  // un vrai déplacement est annulé pour ne pas ouvrir la fiche par mégarde.
  const pointeurs=new Map();
  let ecartPrecedent=0, distanceParcourue=0;
  function deplace(evenement) {
    const precedent=pointeurs.get(evenement.pointerId);
    if(!precedent) return;
    pointeurs.set(evenement.pointerId,{x:evenement.clientX,y:evenement.clientY});
    if(pointeurs.size>=2) {
      const [premier,second]=[...pointeurs.values()];
      const ecart=Math.hypot(premier.x-second.x,premier.y-second.y);
      const boite=cadre.getBoundingClientRect();
      if(ecartPrecedent) {
        zoomeVers(zoom*ecart/ecartPrecedent,(premier.x+second.x)/2-boite.left,(premier.y+second.y)/2-boite.top);
      }
      ecartPrecedent=ecart;
      return;
    }
    const ecartX=evenement.clientX-precedent.x, ecartY=evenement.clientY-precedent.y;
    distanceParcourue+=Math.abs(ecartX)+Math.abs(ecartY);
    decalageX+=ecartX;
    decalageY+=ecartY;
    applique();
  }
  function relache(evenement) {
    pointeurs.delete(evenement.pointerId);
    ecartPrecedent=0;
    if(pointeurs.size) return;
    cadre.dataset.deplace=distanceParcourue>6?'true':'';
    distanceParcourue=0;
    delete cadre.dataset.glisse;
    window.removeEventListener('pointermove',deplace);
    window.removeEventListener('pointerup',relache);
    window.removeEventListener('pointercancel',relache);
  }
  cadre.addEventListener('pointerdown',evenement=>{
    if(evenement.button!==0||evenement.target.closest('.mappemonde-commandes')) return;
    pointeurs.set(evenement.pointerId,{x:evenement.clientX,y:evenement.clientY});
    cadre.dataset.glisse='true';
    window.addEventListener('pointermove',deplace);
    window.addEventListener('pointerup',relache);
    window.addEventListener('pointercancel',relache);
  });
  cadre.addEventListener('dragstart',evenement=>evenement.preventDefault());
  cadre.addEventListener('click',evenement=>{
    if(cadre.dataset.deplace==='true') { evenement.preventDefault(); cadre.dataset.deplace=''; }
  },true);
  cadre.addEventListener('keydown',evenement=>{
    const pas=48;
    const deplacements={ArrowLeft:[pas,0],ArrowRight:[-pas,0],ArrowUp:[0,pas],ArrowDown:[0,-pas]};
    if(deplacements[evenement.key]) {
      decalageX+=deplacements[evenement.key][0];
      decalageY+=deplacements[evenement.key][1];
    } else if(evenement.key==='+'||evenement.key==='=') {
      zoomeVers(zoom*1.5,...centreDuCadre());
    } else if(evenement.key==='-') {
      zoomeVers(zoom/1.5,...centreDuCadre());
    } else if(evenement.key==='0') {
      zoom=1; decalageX=0; decalageY=0;
    } else {
      return;
    }
    evenement.preventDefault();
    applique();
  });
  cadre.querySelectorAll('[data-zoom]').forEach(bouton=>bouton.addEventListener('click',()=>{
    if(bouton.dataset.zoom==='avant') zoomeVers(zoom*1.5,...centreDuCadre());
    else if(bouton.dataset.zoom==='arriere') zoomeVers(zoom/1.5,...centreDuCadre());
    else { zoom=1; decalageX=0; decalageY=0; applique(); }
  }));
  // Un repère atteint au clavier se ramène dans le cadre sans changer l'échelle.
  cadre.querySelectorAll('.repere-carte').forEach(repere=>repere.addEventListener('focus',()=>{
    const boite=cadre.getBoundingClientRect(), point=repere.getBoundingClientRect();
    const dansLeCadre=point.left>=boite.left&&point.right<=boite.right
      &&point.top>=boite.top&&point.bottom<=boite.bottom;
    if(!dansLeCadre) centreSur(Number(repere.dataset.x),Number(repere.dataset.y),zoom);
  }));
  document.querySelectorAll('[data-viser-carte]').forEach(bouton=>bouton.addEventListener('click',()=>{
    centreSur(Number(bouton.dataset.x),Number(bouton.dataset.y),Math.max(zoom,6));
    surligne(bouton.dataset.slug,bouton.dataset.x);
    cadre.scrollIntoView({block:'center',behavior:'smooth'});
  }));
  // Une fiche renvoie ici par « carte.html#lieu-<slug> » : la carte s'y pose.
  function suitAncre() {
    const slug=(location.hash.match(/^#lieu-(.+)$/)||[])[1];
    if(!slug) return;
    const repere=cadre.querySelector(`.repere-carte[data-slug="${CSS.escape(slug)}"]`);
    if(!repere) return;
    centreSur(Number(repere.dataset.x),Number(repere.dataset.y),Math.max(zoom,6));
    surligne(slug,repere.dataset.x);
  }
  window.addEventListener('hashchange',suitAncre);
  window.addEventListener('resize',applique);
  applique();
  suitAncre();
});
