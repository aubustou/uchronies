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
const catalogueSortie=document.querySelector('#catalogue-sortie');
const chips=[...document.querySelectorAll('.chip')];
const selection={niveau:'tous',periode:'toutes'};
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
function correspondAuxFiltres(element,texte) {
  const q=normaliseRecherche(input?.value);
  const [debut,fin]=bornesFrise();
  const annee=Number(element.dataset.anneeDivergence);
  const dansPeriode=!friseDebut || (annee>=debut && annee<=fin);
  const disponible=!filtreDisponibles?.checked || element.dataset.disponible==='true';
  const niveau=selection.niveau==='tous' || element.dataset.niveau===selection.niveau;
  const periode=selection.periode==='toutes' || element.dataset.periode===selection.periode;
  return normaliseRecherche(texte).includes(q) && dansPeriode && disponible && niveau && periode;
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
  if(catalogueSortie) catalogueSortie.textContent=`${visibles} scénario(s)`;
  appliqueFiltresCarte();
}
function appliqueFiltresCarte() {
  document.querySelectorAll('.repere-carte').forEach(repere=>{
    repere.hidden=!correspondAuxFiltres(repere,repere.dataset.recherche);
  });
}
if(input) ['input','search','keyup'].forEach(evenement=>input.addEventListener(evenement,appliqueFiltres));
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

function promptPour(titre, premisse, classe) {
  return `Travaille dans le dépôt des Uchronies et développe ce scénario en français. Conserve la prémisse intacte, écris ou complète le fichier Markdown du scénario, puis mets à jour son \`fiche.yaml\` au schéma v2.

Titre : ${titre}
Classe : ${classe}

Prémisse
${premisse}

Produis une histoire cohérente, incarnée et politiquement plausible dans les limites de cette prémisse. Développe explicitement :

- le point de divergence et ses causes immédiates ;
- une chronologie détaillée des conséquences à court, moyen et long terme ;
- les personnages, institutions, factions et pays décisifs ;
- les transformations sociales, économiques, culturelles, militaires et géopolitiques ;
- les résistances, contradictions et effets imprévus ;
- un état final situé à une date précise, avec ses tensions encore ouvertes ;
- une conclusion narrative forte montrant ce que cette France a gagné, perdu ou déformé.

Écris un véritable scénario développé, structuré par périodes, avec des scènes ou épisodes concrets lorsque cela éclaire les enjeux. Distingue les faits établis de la branche alternative et évite les anachronismes non justifiés.

Avant de terminer, lis \`README.md\`, \`schemas/fiche.schema.json\`, \`motifs.yaml\` et la fiche existante. Conserve les données fiables de la fiche et assure-toi qu’elle contient exactement les champs requis du schéma v2 : \`schema_version: 2\`, \`numero\`, \`slug\`, \`titre\`, \`resume\`, \`date_divergence\`, \`precision_date\`, \`source_idee\`, \`publication\`, \`classement\` et \`relations\`. Les listes \`relations.variantes\`, \`relations.scenarios_apparentes\` et \`relations.collections\` doivent toutes être présentes, même vides.

Mets \`publication.format\` à \`scenario\` lorsque le texte est effectivement développé, mais ne promeus pas la fiche et ne change ni son statut ni son niveau éditorial sans raison explicite. Une fiche en \`bibliotheque\` ou \`canon\` exige \`editorial.question_centrale\`, \`editorial.singularite\` et des \`editorial.motifs\` déclarés dans \`motifs.yaml\`. Respecte les vocabulaires fermés du schéma, la précision réelle de \`date_divergence\`, et les relations réciproques. Lance \`uchronies-verifier\` puis \`uchronies-generer --sortie public\`; ne modifie jamais \`public/\` ni \`site_uchronies/\` à la main.

Termine par un compte rendu concis des fichiers modifiés et des éventuelles incertitudes.`;
}

async function copieTexte(zone, bouton, libelle) {
  try { await navigator.clipboard.writeText(zone.value); }
  catch { zone.select(); document.execCommand('copy'); }
  bouton.textContent='Prompt copié';
  setTimeout(()=>{ bouton.textContent=libelle; },1800);
}

document.querySelectorAll('.generer-prompt').forEach(bouton=>bouton.addEventListener('click',()=>{
  const bloc=document.querySelector('.prompt-genere');
  const texte=bloc.querySelector('textarea');
  texte.value=promptPour(bouton.dataset.titre, bouton.dataset.premisse, bouton.dataset.classe);
  bloc.hidden=false;
  texte.focus();
}));
document.querySelectorAll('.copier-prompt').forEach(bouton=>bouton.addEventListener('click',()=>{
  copieTexte(document.querySelector('.prompt-texte'), bouton, 'Copier le prompt');
}));
document.querySelectorAll('.copier-texte').forEach(bouton=>bouton.addEventListener('click',()=>{
  const zone=document.querySelector(bouton.dataset.cible);
  if(zone) copieTexte(zone, bouton, 'Copier le prompt');
}));
