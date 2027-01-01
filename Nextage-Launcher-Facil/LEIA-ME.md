# Nextage Launcher (criado por Scar2909)
Abre as versões oficiais do Minecraft Java da 1.8.9 em diante. Precisa de uma conta que tenha o jogo.

## Configurar o login (uma vez)
1. Em portal.azure.com, abra "Registros de aplicativo" e crie um novo, para contas pessoais Microsoft.
2. Adicione a plataforma "Aplicativos móveis e de desktop" com a URI http://localhost:8765/callback
3. Copie o "ID do aplicativo (cliente)" para o launcher.
4. Aplicativos novos precisam ser liberados pela Mojang: https://aka.ms/mce-reviewappid
   Sem essa liberação, o login no Minecraft é recusado.

## Executar
No PC: instale o Python 3.12, rode `pip install -r requirements.txt` e `python nextage_launcher.py`.
Para gerar o .exe: envie a pasta (com `.github`) para um repositório no GitHub e baixe o artefato na aba Actions.

## Mods
Com Fabric marcado, os mods ficam em .nextage/perfis/<versão>/mods.
O Nextage Client só funciona na 1.21.11 (precisa também do Fabric API).
O arquivo launcher.json guarda o acesso à sua conta: não o envie para ninguém.
