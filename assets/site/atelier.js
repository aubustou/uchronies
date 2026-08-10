function promptPour(titre, premisse, classe) {
  return `Rédige en français un scénario complet d’uchronie à partir de la divergence suivante.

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

Écris un véritable scénario développé, structuré par périodes, avec des scènes ou épisodes concrets lorsque cela éclaire les enjeux. Distingue les faits établis de la branche alternative et évite les anachronismes non justifiés.`;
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
