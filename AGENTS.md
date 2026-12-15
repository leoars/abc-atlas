# ABC Atlas na web

- Site estático em https://abcatlas.app/. A versão publicada pela AWS usa o Linux-01, com Caddy e HTTPS. O endereço www preserva o caminho e redireciona ao domínio principal. A página do GitHub Pages na branch main presta suporte à versão 1.0. Preserve os links antigos.
- Edite tools/text.txt e tools/build.py. Rode python3 tools/build.py para atualizar as oito páginas, robots.txt e sitemap.xml. Não copie o código privado do iOS. A amostra em tools/demo.json contém apenas nomes e capitais de 22 países em oito idiomas.
- Mantenha “bandeira” no título brasileiro e o termo local nos demais idiomas. O jogo usa cinco perguntas por rodada. Sem contas, rastreamento ou publicidade. Não prometa conteúdo pago como gratuito.
- Para publicar, gere o pacote com bash deploy/package.sh /caminho/site.tar.gz. A partir do guia LEIA-ME.md do Linux-01, use SSM com deploy/install.sh, anexo site.tar.gz, argumento abcatlas. Rode a prévia, confira o hash da versão e repita com --aplicar. O link /srv/abcatlas/app aponta para o pacote atual. O Caddy só muda pelo instalador oficial servidor/instala-caddy.sh com deploy/abcatlas.caddy e prévia. Não reinicie serviços compartilhados.
- Valide os oito idiomas, o jogo, suporte, privacidade, App Store e o redirecionamento www. Nunca coloque credenciais de publicação no projeto.
