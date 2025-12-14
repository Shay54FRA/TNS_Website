A Propos des blocks

Le fichier "Base.html" sert de squelette aux autres pages. Via les fonctionnalités de {% block title %} et {% endblock %} et {% block content %}, les autres pages vont utiliser le code de Base.html grâce au {% extends 'Base.html' %} puis en remplissant les balises ci-dessus on peut reprendre directement à partir de là où est placée la balise dans le Base.html. Cela permet d'éviter les copier-coller et de réduire drastiquement la quantité de code dans chaque page pour reproduire à chaque fois la même esthétique de sidebar et topbar

