# Auditoria de credenciais: FTP, Web (DVWA) e SMB

**Santander — Cibersegurança do Zero à Prática | DIO**

Projeto de estudo sobre segurança de autenticação, desenvolvido na modalidade flexível de documentação e exemplos de código prevista no enunciado do desafio.

> **Escopo:** pesquisa técnica, roteiro de laboratório e simulação local executada com dados fictícios. Nenhuma máquina Kali/Metasploitable foi iniciada e nenhum teste real de FTP, DVWA, SMB ou Medusa foi executado. As evidências são da simulação, não de uma invasão.

## 1. Objetivo

Compreender a exploração de credenciais frágeis em diferentes serviços, estudar os recursos de auditoria do Medusa, distinguir força bruta de password spraying e propor mecanismos para proteger sistemas de autenticação.

## 2. Conceitos estudados

| Conceito | Descrição |
|---|---|
| Força bruta | Tentativas repetidas de adivinhar uma credencial; uma busca exaustiva explora todas as combinações de um espaço definido. |
| Ataque de dicionário | Utiliza uma lista de senhas candidatas em vez de uma busca exaustiva. |
| Password spraying | Verifica uma ou poucas senhas em várias contas. Pode evidenciar reutilização de senhas. |
| Enumeração | Identificação de informações sobre contas, recursos e serviços. |
| Credential stuffing | Tentativas de reutilização de credenciais obtidas de outras origens. |

A classificação Brute Force (T1110) do MITRE ATT&CK contempla, entre outras variantes, Password Guessing (T1110.001) e Password Spraying (T1110.003).

## 3. Topologia do laboratório proposto

O Windows pode ser mantido como sistema operacional principal, utilizando VirtualBox para executar os sistemas convidados.

```mermaid
flowchart LR
    subgraph PC["Computador Windows — VirtualBox"]
        subgraph LAB["Rede host-only — sem internet"]
            K["Kali Linux<br/>Medusa, Nmap, smbclient"]
            M["Metasploitable 2<br/>FTP e SMB"]
            D["DVWA<br/>Aplicação web vulnerável"]
            K -->|"FTP / SMB"| M
            K -->|"HTTP em laboratório"| D
        end
    end
```

| Componente | Configuração sugerida |
|---|---|
| Kali Linux | 2 vCPUs, 4 GB RAM |
| Metasploitable 2 | 1 vCPU, 1 GB RAM |
| DVWA | Aplicação no ambiente vulnerável, quando disponível e compatível |
| Rede | Host-only, sem gateway externo |
| VirtualBox | Adaptadores bridge e NAT desligados durante a auditoria |

A rede host-only permite a comunicação entre as VMs e o hospedeiro. Ela é distinta do modo Rede Interna, que também isola o hospedeiro. A opção host-only segue o enunciado do curso. Não redirecionar portas nem expor o Metasploitable 2 ou DVWA à internet; limitar também o acesso ao hospedeiro.

### Preparação futura (não executada)

1. Instalar o VirtualBox para Windows.
2. Importar a imagem pré-configurada oficial do Kali Linux.
3. Baixar o Metasploitable 2 da Rapid7, extrair e criar uma VM utilizando seu disco virtual.
4. Configurar os dois adaptadores na mesma rede host-only; ajustar IPs da mesma sub-rede sem gateway. Desativar demais adaptadores.
5. Caso seja necessário atualizar ou instalar ferramentas, utilizar NAT temporariamente apenas no Kali, remover antes da atividade e manter o alvo desconectado de redes externas.
6. Criar snapshots das máquinas e confirmar o isolamento.
7. Verificar se os serviços FTP, SMB e a aplicação DVWA estão disponíveis; registrar versões, portas e condições de teste.

## 4. Ferramentas e metodologia

| Ferramenta | Papel no exercício |
|---|---|
| Kali Linux | Ambiente de auditoria |
| Medusa | Auditoria de autenticação por módulos e verificações paralelas |
| Nmap | Identificação de serviços em redes autorizadas |
| smbclient | Validação independente de acesso SMB |
| DVWA | Aplicação web intencionalmente vulnerável para treinamento |

Comandos de preparação e consulta previstos para o Kali:

```bash
# Consultar interface de rede e documentação disponível.
ip addr
medusa -h
medusa -d
nmap --version
smbclient --version
```

Esses comandos são exemplos documentais para uma execução futura, e não saídas coletadas neste projeto. No Medusa, a lista de módulos e a ajuda permitem determinar se o serviço e a versão do protocolo são suportados. A ferramenta possibilita indicar arquivos de usuários e senhas e controlar a concorrência. Todas as verificações devem ser limitadas ao ambiente autorizado e a contas conhecidas de teste.

### 4.1 FTP

O FTP utiliza autenticação para controlar o acesso a arquivos e, em sua forma tradicional, não protege as credenciais com criptografia durante o transporte. Senhas previsíveis podem facilitar o acesso indevido.

**Roteiro conceitual:** identificar a disponibilidade do serviço FTP no laboratório (tipicamente TCP 21), definir uma conta fictícia, avaliar um pequeno conjunto de senhas de teste e conferir o resultado com um cliente FTP independente. Confirmar apenas o acesso a um recurso de teste, sem alterar arquivos.

**Mitigação:** substituir FTP sem criptografia por alternativas adequadas, como SFTP ou FTPS; usar senhas exclusivas ou chaves quando aplicável, restringir acessos, monitorar falhas e desativar acesso anônimo quando desnecessário.

### 4.2 Aplicação web — DVWA

Em um formulário de login, um ataque de adivinhação pode tentar várias combinações de usuário e senha. A ausência de limitação de tentativas, a exposição de mensagens diferenciadas e autenticação fraca ampliam os riscos.

**Roteiro conceitual:** em uma instância local de DVWA, definir uma conta fictícia, estudar a requisição e a resposta de autenticação e comparar o comportamento de uma credencial válida com uma inválida. Tokens CSRF, cookies, redirecionamentos e desafios de autenticação podem impedir uma automação simples; respostas HTTP 200 ou 302 não demonstram por si só autenticação válida.

**Mitigação:** MFA, limitação de tentativas, mensagens genéricas de falha, gerenciamento seguro de sessão, TLS, armazenamento de senhas por algoritmos apropriados de derivação e registros de eventos de autenticação.

### 4.3 SMB e password spraying

O SMB permite compartilhamento de arquivos e recursos de rede, normalmente pelas portas TCP 445 ou 139 em ambientes legados. Um conjunto de senhas previsíveis ou compartilhadas entre usuários aumenta o risco de comprometimento de contas.

**Roteiro conceitual:** inventariar as contas próprias de teste, identificar os compartilhamentos autorizados e avaliar a política de senhas com um conjunto sintético de candidatos. Caso a auditoria aponte sucesso, validar a identidade e o acesso a um compartilhamento protegido usando smbclient, com senha informada interativamente. Acesso anônimo ou convidado não é confirmação de credencial válida.

**Mitigação:** senhas exclusivas, desativação do SMBv1, segmentação, firewall, privilégio mínimo, revisão dos compartilhamentos, monitoramento de falhas em múltiplas contas e MFA nos fluxos de identidade que o suportam. O SMB legado não oferece MFA interativo por si só.

## 5. Wordlists didáticas

Os arquivos [usuarios.txt](wordlists/usuarios.txt) e [senhas.txt](wordlists/senhas.txt) contêm somente dados inventados para a simulação:

| Usuários fictícios | Candidatos fictícios |
|---|---|
| lab_ana | demo1 |
| lab_beto | demo2 |
| lab_carla | demo3 |

Nenhum dado representa uma conta real ou senha comprovada do Metasploitable. Não utilizar listas de vazamentos ou credenciais corporativas reais.

## 6. Demonstração prática alternativa: simulador sem rede

O arquivo [simulacao.py](scripts/simulacao.py) implementa uma verificação de igualdade em memória para três contas fictícias. Utiliza apenas a biblioteca padrão do Python e dois trabalhadores locais para demonstrar verificações independentes.

O script compara quatro cenários: tentativas contra uma conta (modelo FTP), combinações entre contas e senhas (modelo web), uma senha igual avaliada em múltiplas contas (modelo de spraying SMB) e o mesmo dicionário aplicado a senhas exclusivas fora da lista. Não conecta a um serviço, não aceita IPs e não implementa protocolos de autenticação reais.

Para reproduzir no Windows, com Python instalado:

```powershell
py -3 scripts/simulacao.py
```

No Linux, executar:

```bash
python3 scripts/simulacao.py
```

### Resultados efetivamente obtidos

O simulador foi executado com Python 3.12; as verificações automáticas passaram. O registro original está em [resultado-simulacao.txt](evidencias/resultado-simulacao.txt).

| Cenário simulado | Tentativas | Correspondências | Rejeições |
|---|---:|---:|---:|
| FTP — adivinhação de senha | 3 | 1 | 2 |
| Web — combinações | 9 | 2 | 7 |
| SMB — password spraying | 3 | 2 | 1 |
| Senhas exclusivas fora da lista | 9 | 0 | 9 |

Na primeira condição, duas contas fictícias compartilham a mesma senha; no cenário protegido, cada conta tem uma senha diferente e nenhuma está na lista de candidatos. O contraste ilustra o risco da reutilização de senhas e de candidatos previsíveis.

**Limitação:** o resultado decorre de dados definidos previamente. Não comprova a eficácia do Medusa em um serviço real, a segurança de senhas específicas ou a resistência absoluta a outras listas. Não mede rate limiting, MFA, latência, bloqueios nem particularidades dos protocolos citados.

## 7. Falsos positivos e limitações de testes reais

| Situação | Como interpretar |
|---|---|
| Acesso convidado no SMB | Pode indicar permissão anônima, não autenticação válida. |
| HTTP 200/302 | Pode indicar erro, redirecionamento ou autenticação válida; verificar estado da sessão e recurso protegido. |
| Timeout ou porta fechada | Indica falha de comunicação ou indisponibilidade, não necessariamente senha incorreta. |
| Bloqueio de conta | A política de proteção pode causar rejeição mesmo com credencial correta. |
| Protocolo legado | Medusa e clientes modernos podem negar dialetos obsoletos; registrar a incompatibilidade, sem reativar SMBv1 no hospedeiro. |

Em auditoria autorizada, a validação independente e a comparação de controles positivos e negativos reduzem interpretações errôneas. Um teste de senha sem MFA não demonstra acesso completo quando o segundo fator é obrigatório.

## 8. Recomendações defensivas

- Adotar senhas longas, exclusivas e preferencialmente geradas por gerenciadores de senhas.
- Implementar MFA onde o fluxo de autenticação permitir.
- Limitar tentativas e acompanhar falhas por conta e por origem, considerando riscos de bloqueio indevido.
- Usar criptografia de transporte e protocolos atualizados; desativar serviços desnecessários.
- Segmentar redes e restringir portas e privilégios.
- Monitorar tentativas distribuídas entre várias contas.
- Registrar eventos sem armazenar senhas ou tokens em texto claro.
- Realizar testes periódicos de segurança em ambientes autorizados.

## 9. Reflexão e conclusão

O estudo evidencia que falhas de autenticação podem ter impacto em diferentes serviços, embora as características de FTP, aplicações web e SMB exijam abordagens específicas. A IA pode ajudar na interpretação de registros e documentação, mas não substitui o domínio de protocolos, a validação independente e o respeito ao escopo autorizado.

A demonstração local permite observar de forma reprodutível a relação entre senhas previsíveis, reutilização e tentativas de autenticação. A próxima etapa, caso haja disponibilidade de infraestrutura, é montar o laboratório e comparar os resultados de ferramentas reais com os conceitos documentados.

## 10. Estrutura do projeto e entrega

```text
README.md
wordlists/
  usuarios.txt
  senhas.txt
scripts/
  simulacao.py
evidencias/
  resultado-simulacao.txt
```

Este projeto segue a alternativa de estudos, reflexões e exemplos de código permitida pelo enunciado da DIO. Não inclui capturas da execução de VMs ou ferramentas reais, pois não foram executadas. Para a entrega, criar repositório público, publicar os arquivos, assistir às aulas exigidas e informar o link na plataforma.

## Referências

- [Kali Linux — Medusa](https://www.kali.org/tools/medusa/)
- [Kali Linux — Importar VM pré-configurada](https://www.kali.org/docs/virtualization/import-premade-virtualbox/)
- [Oracle VirtualBox — Redes virtuais](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html)
- [Rapid7 — Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2/)
- [DVWA — Repositório oficial](https://github.com/digininja/DVWA)
- [Nmap — Manual](https://nmap.org/book/)
- [Samba — smbclient](https://www.samba.org/samba/docs/current/man-html/smbclient.1)
- [MITRE ATT&CK — Brute Force T1110](https://attack.mitre.org/techniques/T1110/)
- [MITRE ATT&CK — Password Spraying T1110.003](https://attack.mitre.org/techniques/T1110/003/)
- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [Microsoft Learn — Versões do SMB](https://learn.microsoft.com/en-us/windows-server/storage/file-server/troubleshoot/detect-enable-and-disable-smbv1-v2-v3)
- [DIO — Guia GitHub Quick Start](https://github.com/digitalinnovationone/github-quickstart)

**Uso exclusivo para aprendizagem e auditoria autorizada.**
