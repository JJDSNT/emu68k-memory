# Proposta: reserva virtual nativa com backing contabilizado

Data: 2027-01-02 UTC. Estado: **proposta arquitetural para avaliação de Jaime Dias**.
O proprietário considerou satisfatória a extensão experimental da A2 e solicitou
este aprofundamento documental. Isso não aprova implementação no kernel, R2,
mudança de SDK, alteração de outros repositórios ou PR upstream.

## 1. Recomendação e limite da proposta

Proponho um serviço opt-in de **intervalos virtuais possuídos**, inicialmente
nos nativos x86_64 e AArch64, alojado em `kernel.resource`. O serviço separaria:

1. propriedade de um intervalo no espaço virtual global;
2. obtenção de backing por alocações contabilizadas do TLSF;
3. associação e remoção dessas páginas pelas MMUs existentes;
4. referências ativas que impedem retirar ou devolver o backing.

O TLSF continua gerindo a RAM nativa. A reserva virtual não vira um MemHeader de
RAM, não aumenta `AvailMem()` e não cria um segundo orçamento físico. As páginas
são obtidas antes de informar sucesso na operação de compromisso. Sem swap,
overcommit, compactação de alocações vivas, espaços de endereços por processo
ou compromisso automático por page fault nesta primeira proposta.

Esse núcleo pode ser um serviço genérico do AROS. Um consumidor não precisa
ser um emulador: pode querer uma região de dados que cresça sem mudar seus
endereços. **A utilidade e os ganhos desses outros consumidores são hipóteses**,
não novos resultados da A2. O kernel não conhece Chip RAM, endereços 68k, hunks,
JIT, handles ou políticas de heap guest.

Para o m68kemu, recomendo avaliar uma **janela única com Chip RAM densa e Fast
RAM de backing variável**. Isso conserva o cálculo `base + endereço_guest`
para bytes efetivamente acessíveis. Não implica manter todos os acessos, scans,
interfaces e pressupostos atuais sem alterações. A alternativa segmentada
continua válida e não é descartada por preferência estética pela paginação.

## 2. Evidência aceita e fatos de fonte

Base documental deste trabalho: pesquisa em `bed55f93aa1be098bc5f972a4a21dbe17e36c8d1`;
AROS inspecionado em `d96306948f915be86de7628784408d8e57e6074c`.
Nenhum experimento, build ou boot foi repetido para redigir esta proposta.

| Base | O que sustenta | O que não sustenta |
| --- | --- | --- |
| [A2: resultados nativos](../results/A2/2027-01-01-native-elastic-primitives/RESULTS.md) | Quatro boots por arquitetura; 140 ciclos por alvo, 35 com backing fisicamente diferente; bytes e endereço da outra página preservados | Serviço de reserva, janela esparsa de 4 GiB ou integração elástica do m68kemu |
| [Snapshots e análise](../results/A2/2027-01-01-native-elastic-primitives/analysis.json) | Unmap sozinho não devolveu RAM; FreeMem devolveu blocos de 12 KiB, dos quais uma página de 4 KiB era mapeada; reutilização independente observada | Que padding e metadados tenham custo zero ou que o hypervisor devolva residência física |
| [Custos de mapeamento](../results/A2/2027-01-01-native-elastic-primitives/cycles.csv) | Primeira divisão reteve 8 KiB por boot; ciclos posteriores não acrescentaram retenção naquela região | Recuperação de tabelas em muitas regiões virtuais e contextos distintos |
| [Lacunas identificadas](../results/A2/2027-01-01-native-elastic-primitives/MISSING-CAPABILITIES.md) | MEMF_VIRTUAL não fez reserva sem RAM; tradução física genérica devolveu o alias; limites exclusivos ULONG não representam 2^32 | Ausência de MMU, necessidade de substituir TLSF ou impossibilidade arquitetural de endereçar 4 GiB |
| [Fonte numerada](../results/A2/2027-01-01-native-elastic-primitives/raw/source-contracts.txt) e [suplemento](../results/A2/2027-01-01-native-elastic-primitives/raw/source-supplement.txt) | Interfaces e implementações Exec/kernel/MMU, capacidade fixa do m68kemu, ABI do engine e DMA | Qualificação automática de todas as chamadas nativas ou de hardware real |
| [Contrato TLSF](../results/A2/2027-01-01-native-elastic-primitives/raw/tlsf-free-contract.txt) | Liberação usa a unidade de alocação inteira; existem callbacks de alocação alinhada | Que um ponteiro interior possa ser liberado, ou que o callback alinhado já seja uma API pública qualificada |

Os nativos foram AROS standalone em QEMU/TCG. x86_64 usou kernel próprio da
revisão fixada, com bibliotecas de filesystem de procedência experimental.
AArch64 reutilizou o controle experimental reportado como `8ccf1f6826`:
os blobs críticos comparados são iguais, mas a correspondência completa entre
fonte, SDK e binários continua não qualificada. Modos VA observados: 48 e 39
bits, respectivamente. Os JITs traduziram de fato e passaram 23 checks por boot;
o teste era um domínio inteiramente backed de 64 KiB, não memória guest esparsa.

O trabalho original do m68kemu é atribuído a Fabian Schmieder; a evolução de
compatibilidade e o JIT, a Michele Dipace (kaffeine), conforme a
[proveniência existente](current-architecture.md). Esta proposta complementa
esses desenhos e os mecanismos MMU/TLSF do AROS Development Team; não os
reclassifica como implementações deste projeto.

## 3. Organização mínima no AROS

```mermaid
flowchart TD
    C[Consumidor genérico ou m68kemu] --> V[Serviço VM em kernel.resource]
    V --> R[Propriedade do intervalo virtual]
    V --> B[Adaptador de backing contabilizado]
    B --> T[TLSF e despacho de memória Exec existentes]
    V --> M[Adaptadores MMU x86_64 e AArch64]
    M --> P[Tabelas de páginas e sincronização existentes]
    C --> D[Acesso a bytes: base estável + offset]
    P -. estabelece a vista .-> D
```

O serviço atua nas mudanças de backing e na obtenção de leases. Não precisa
ser chamado para cada load/store válido da CPU. A validação de memória guest
e os custos do interpretador/JIT são uma camada diferente.

### 3.1. Propriedade virtual antes de criar aliases

A opção mínima recomendada é uma **arena VA de serviço declarada pela plataforma**,
inicializada antes de ser disponibilizada aos consumidores. Ela seria excluída
dos mapas identity de RAM, kernel, bootstrap, firmware, MMIO e regiões de
dispositivos presentes ou reservadas pela plataforma. Base e tamanho são política
do port e da configuração de boot, não constantes escolhidas pelo m68kemu.

Dentro dela, um registro global de intervalos livres/reservados concede uma
janela com base imutável até `Release`. Uma lista ordenada com fusão de intervalos
é uma escolha inicial simples; uma árvore só se justificaria por escala medida.
Um lock curto protege a reserva/liberação; não fica preso durante AllocMem,
esperas, IPI ou I/O. A reserva consome descritores, não backing proporcional à
capacidade. Metadados de páginas/extents aparecem somente ao comprometer memória.

Todos os caminhos públicos de mapeamento, desmapeamento e proteção precisam
respeitar essa exclusão, inclusive `KrnMapGlobal`, `KrnUnmapGlobal` e o caminho
de `KrnSetProtection`. Um chamador legado sem autorização não pode sobrescrever
nem os buracos de uma janela. O backend interno do serviço usa os mecanismos
MMU existentes mediante propriedade verificada; não precisa chamar um LVO que
ele próprio acabaria rejeitando.

Essa escolha evita exigir, no primeiro passo, um inventário transacional de
**todo** mapa legado arbitrário: protege-se uma classe VA dedicada. Ainda exige
auditar bootstrap, mapeadores internos, BARs e caminhos que contornam os LVOs.
Uma região só é elegível depois dessa auditoria. Hotplug/mapeamentos futuros que
conflitem devem falhar explicitamente; não se desloca uma janela viva. Uma
plataforma sem região elegível anuncia indisponibilidade. Não se escolhe um
endereço aparentemente livre para fabricar suporte.

AROS mantém um espaço de endereços compartilhado. O handle registra propriedade
e vida útil, não cria isolamento de segurança contra código privilegiado que
escreva em tabelas diretamente. Nem este serviço nem o m68kemu viram um sandbox.

### 3.2. Backing com TLSF preservado

Um adaptador interno obtém **alocações independentes** de RAM nativa pelo despacho
Exec e pelo TLSF, retendo o ponteiro original, tamanho, páginas utilizáveis,
restrições nativas e a informação de cobrança. A associação utiliza esses tokens,
nunca um endereço físico arbitrário enviado pelo consumidor.

A opção de produção a qualificar é expor internamente a alocação alinhada já
presente em `MemHeaderExt`/TLSF pelo mesmo despacho e disciplina de locks de Exec.
Não se chama o callback diretamente a partir de aplicações. Isso requer validar
fragmentos mínimos, bordas, alinhamento e concorrência; a existência do callback
não é essa qualificação. Não há proposta de mudar o algoritmo TLSF ou converter
seus MemHeaders para o page allocator genérico.

Um fallback verificável é a alocação comum com padding e alinhamento interno,
guardando o token bruto inteiro, como na A2. O experimento usou 12 KiB para
obter uma página interior de 4 KiB; isso não é uma meta de eficiência. Se esse
fallback for usado, sua cobrança inteira aparece nos números. Blocos maiores
podem amortizar padding, mas só são devolvidos quando **toda a unidade bruta**
deixa de ter aliases/referências. A granularidade de decommit e a de devolução
física não podem ser confundidas.

Nunca se aplica FreeMem a um endereço interior ou a uma fração do velho bloco
de 32 MiB: o TLSF inspecionado libera a alocação identificada pelo header,
ignorando o tamanho informado em seu callback de free. O orçamento físico real
continua sendo reduzido/aumentado por alocações/liberações nativas normais.

O adaptador inicial é qualificado para os pools de RAM nativa cujo mapeamento e
tradução física são conhecidos nos dois ports. Um MemHeader gerido por outro
driver não é presumido identity/contíguo. Um futuro port fornece um adaptador
compatível ou retorna `UNSUPPORTED`, sem fingir suporte genérico.

### 3.3. Serviço e interfaces candidatas

Os nomes abaixo são **notação de contrato**, não headers implementados nem ABI
aprovada. O local sugerido é `kernel.conf`, acrescentando novos vetores/versionamento
sem ocupar slots reservados a outras compatibilidades, mais um header próprio
de recurso e geração dos protótipos. MEMF_VIRTUAL/AllocMem legados não mudam de
significado silenciosamente.

| Operação candidata | Contrato necessário |
| --- | --- |
| `KrnVMGetCaps` | Versão/tamanho da estrutura; granule, alinhamento e capacidade máxima; tipos de backing, restrições de contexto, sincronização e perfil CPU/DMA realmente qualificados |
| `KrnVMReserveA` | Recebe capacidade e alinhamento, devolve handle opaco e base; não faz AllocMem do payload. Valida overflow, canonicidade e conflito. Não oferece MAP_FIXED em endereço alheio |
| `KrnVMCommitA` | Compromete um intervalo alinhado ainda vazio com backing pertencente ao serviço; opções incluem clear, permissões e restrições de RAM. Falta de RAM falha antes de informar sucesso |
| `KrnVMDecommit` | Remove backing de intervalo alinhado sem leases ativos; mantém a reserva e sua base. Retorna apenas após a sincronização exigida para reutilizar os tokens |
| `KrnVMPinSpan` / `KrnVMUnpin` | Valida o span inteiro, retém objeto/backing e devolve lease. Modo CPU exige bytes acessíveis; modo DMA exige capacidade/plataforma apropriadas. Não compromete páginas implicitamente |
| `KrnVMQuery` | Distingue capacidade virtual, bytes comprometidos, unidades brutas de backing, metadados e estado/geração. Não denomina isso RSS nem soma aliases como RAM adicional |
| `KrnVMQueryPhysicalRun` | Sob lease, retorna status e maior prefixo fisicamente contíguo. Endereço físico zero não serve como único discriminante de erro; não é endereço de barramento |
| `KrnVMRelease` | Só libera janela vazia, sem leases/transações/referências além da posse a encerrar; caso contrário BUSY. Não descarta backing vivo implicitamente |

Capacidades e limites exclusivos usam inteiros de 64 bits; endereços nativos
usam o tipo nativo, e endereços guest continuam de 32 bits. Estruturas levam
`size_of`/versão. A API recusa casos não suportados antes de alterar o estado.
Erros distinguem argumento/faixa, falta de VA, falta de RAM, ocupado, não
suportado e objeto danificado. Esses resultados não são fundidos em NULL.

Não incluir inicialmente importação de RAM física arbitrária, mapeamento de
device memory, compartilhamento entre objetos, remap substituindo páginas vivas,
evicção ou callbacks de aplicação executados sob locks do kernel. O consumidor
obtém backing denso do serviço uma vez para sua região fixa; importação de
buffers externos seria extensão separada, com propriedade/cache/lifetime próprios.

## 4. Ciclo de vida, falhas e sincronização

Estados por intervalo: reservado vazio, em compromisso, comprometido, em
retirada e, excepcionalmente, em quarentena. O handle tem geração e referências;
não pertence obrigatoriamente a uma só Task. O encerramento da Task criadora
não destrói memória que outro cliente ou uma operação assíncrona ainda usa.
O cliente continua responsável por encerrar sua unidade de recursos. Falha de
cleanup mantém/quarentena memória com diagnóstico; não produz use-after-free.

**Commit:** validar e serializar a operação; reservar metadados e obter backing;
limpar bytes antes da exposição; preparar recursos de tabelas/rollback antes
das escritas; mapear; concluir barreiras e shootdown; publicar o estado comprometido.
O consumidor não acessa o intervalo em preparação. Páginas já válidas fora dele
mantêm endereços e conteúdo. Não há promessa de publicação atômica de múltiplas
PTEs para CPUs que deliberadamente acessem a faixa antes do retorno.

**Decommit:** o consumidor primeiro torna suas execuções e usuários quiescentes
e invalida referências derivadas, como código traduzido. O serviço fecha a faixa
a novos pins, recusa pins vivos, remove os aliases, aguarda a conclusão MMU/TLB
e só então devolve unidades brutas elegíveis ao TLSF. O identity map dos donors,
usado pelo sistema nativo, não é removido. Na janela realmente reservada, o
buraco fica sem mapeamento: não se restaura um identity map como no controle A2.

Falha normal deve preservar o mapa lógico anterior. Como os mappers atuais
admitem falha parcial, isso demanda planejamento/registro de progresso e caminho
de rollback, não apenas traduzir seu booleano. Se não se consegue desfazer uma
mudança com segurança, o resultado é **objeto em quarentena**, mantendo posse VA
e todos os tokens potencialmente referenciados. Não retornar NOMEM sugerindo
estado intacto nem liberar RAM que talvez continue mapeada. Alocações de tabelas
retidas podem permanecer cobradas mesmo após rollback; isso deve ser reportado.

A primeira versão deve operar em contexto de Task que possa aguardar, com
interrupções habilitadas e fora de contextos em que o port só conclua o shootdown
assincronamente. Isso é uma precondição verificável, não uma mudança silenciosa
do contrato de KrnMapGlobal para todos os drivers. Chamadas inadequadas falham
antes da mutação; não se adiciona uma fila de commits diferidos na versão mínima.

Ordem de responsabilidades: lock curto do registro VA; transação serializada do
objeto; alocação por Exec/TLSF sem spinlock de PTE preso; escrita de tabelas sob
serialização arquitetural; shootdown sem prender um lock de que a outra CPU
precise. Locks de dados não tornam seguro esperar IPI sob Disable/Forbid.
O x86_64 já documenta esse cuidado e possui lock de PTEs; AArch64 precisa da
qualificação/serialização correspondente. Barreira TLB não resolve sozinha a
corrida entre dois escritores de tabelas.

No AArch64, revisar as transições de descritores, em particular a troca de um
descritor válido por outro e a divisão de blocos, para determinar onde o port
precisa de break-before-make. Comprometer uma página vazia e descomprometer
uma página válida são as únicas transições de payload do perfil inicial.
O serviço publica o novo estado somente após a conclusão da transição exigida
pelo backend. O teste A2 em TCG não certifica esse protocolo em hardware.

Inicialmente, usar páginas pequenas nas regiões elásticas evita prometer split
de superpáginas sem alocação durante retirada. Otimização para blocos de 2 MiB
é posterior; regiões densas imutáveis podem ser tratadas separadamente se o
backend garantir seus contratos. Não se desenha outro construtor de page tables.

## 5. Contabilização e recuperação de metadados

Uma reserva de capacidade C compromete **metadados de posse**, não C bytes de
RAM. Ao comprometer U bytes lógicos, obtêm-se tokens nativos de cobrança A,
possivelmente A > U por alinhamento/arredondamento. A cobrança real nunca é
substituída por U para fabricar economia.

O adaptador deve fornecer os tamanhos de alocação conhecidos e, para TLSF
qualificado, a cobrança do próprio allocator sob sua disciplina de locking.
Não se atribui a um objeto o delta de AvailMem medido antes/depois com outras
CPUs concorrentes. Custos de allocator não observáveis ficam explícitos, não zero.
O serviço não retira RAM fora de Exec nem a acrescenta virtualmente à MemList.

Tabelas globais podem ser compartilhadas por várias janelas. Manter um orçamento
de page tables do **serviço/arena**, separado do backing privado, evita cobrar a
mesma tabela duas vezes. Instrumentar a obtenção/uso/retensão de tabelas nos
backends; uma Query por objeto não inventa atribuição exclusiva onde ela não existe.

Há duas políticas possíveis, que precisam ser escolhidas antes de implementação:

- mínimo inicial: reusar tabelas vazias, contabilizar sua retenção e impor um
  orçamento; ao atingir o limite, falhar em novos compromissos que exijam tabelas;
- extensão posterior: recolher tabelas vazias mediante protocolo seguro de
  walkers, referências e TLB, sem invalidar o esquema x86_64 que hoje as adiciona
  permanentemente e usa essa propriedade em seu planejamento sem lock.

Recomendo a primeira para limitar o escopo, **desde que exista uma arena VA finita,
reutilização dos intervalos e limite aplicado antes de consumir metadados**.
Sem esse teto, contextos pequenos em muitas regiões poderiam acumular o custo
de 8 KiB observado por split. Release não pode prometer recuperar esse custo
sem implementar a segunda política. Seu custo global continua no orçamento nativo.

## 6. Tradução física, buffers e DMA

O registro de backing pode resolver VA→PA **das regiões controladas pelo serviço**,
sem exigir inicialmente um page-table walker universal. Isso só é correto porque
outros mapeadores não podem alterar essas regiões. KrnVirtualToPhysical pode
delegar essa classe ao novo registro, mantendo o caminho legado fora dela.
Buraco/em preparação tem status distinto na nova interface; uma tradução
instantânea nunca é uma garantia de lifetime.

Perfil inicial recomendado: `CPU_SPANS`, com leases sobre bytes comprometidos.
Não declarar DMA genérico automaticamente. Para um perfil `DMA_SPANS`, é preciso
também adaptar e qualificar CachePreDMA/CachePostDMA nos ports selecionados:
tradução correta, prefixo físico contíguo, direção/cache, alinhamentos e vida útil.
Um prefixo pode terminar na primeira página mesmo quando o span CPU é contíguo.

O chamador mantém seu lease até a conclusão real de I/O e do protocolo de cache;
CachePostDMA não é, por si só, prova de que o hardware terminou. Endereços
físicos de CPU não são automaticamente endereços de barramento: permanecem as
responsabilidades de driver/HIDD, máscaras DMA e tradução específica da plataforma.
Sem uma cadeia qualificada, usar um buffer convencional de cópia ou recusar a
exportação. Não alterar silenciosamente todos os drivers para acreditar em aliases.

No m68kemu, spans enviados a APIs nativas exigem validação de toda a faixa e
pins ligados ao ciclo já existente de IORequests, WaitIO/AbortIO, mensagens e
destruição do contexto. Bytes guest continuam big-endian; estruturas tipadas
continuam usando conversão/shadows. Um alias contíguo não corrige endianness,
alinhamento de estruturas nem torna dispensáveis cópias de representação.

## 7. Chip RAM convencional e Fast RAM elástica

A fonte fixada usa RGN_CHIP/RGN_FAST, limite baixo `M68KEMU_CHIP_END=0x200000`,
reservas de vetores/bibliotecas e exclusões CIA/custom/ROM. Esse desenho é
preservado semanticamente; o intervalo baixo inclui mais do que payload Chip RAM.
Guest MEMF_CHIP não deve ser confundido automaticamente com uma exigência nativa
MEMF_CHIP ou de DMA de uma máquina Amiga física.

| Região guest | Tratamento proposto | Invariante |
| --- | --- | --- |
| Vetores, stubs/bibliotecas e região baixa/Chip existente | Backing denso, adquirido na criação e mantido até o último usuário do chipset/contexto | Mesmos endereços e capacidade; sem encolhimento ou paginação de Chip RAM |
| ROM/reservas legíveis e stacks | Comprometer os intervalos necessários para conservar a semântica atual; inicialmente manter densa a reserva ROM compatível | Não transformar leituras antes válidas em faults nativos; stacks não são fixados no topo móvel da RAM física |
| Fast RAM elegível | Capacidade lógica escolhida na criação; backing comprometido antes de uma alocação guest ter sucesso e retirado quando páginas/unidades inteiras ficarem livres | Endereços guest e base nativa de janela não mudam |
| CIA/custom, handles e regiões excluídas | Mesma decodificação/representação e regras atuais | Não anunciar buracos de MMIO/handles como RAM livre |

Uma só janela `[G, G+C)` contém os offsets de todas essas regiões. Chip RAM pode
ter backing nativo convencional distinto dos donors Fast e mesmo assim aparecer
em `G+offset_chip`. O interpretador e o engine não precisam escolher outra base
para acessar Chip versus Fast. Não se impõe contiguidade **física** à Fast RAM.
O pedido de backing denso/contíguo para Chip é atendido ou falha, sem mudar para
uma Chip RAM fragmentada quando o consumidor exigir essa propriedade.

Se um componente precisar manter um buffer Chip já existente, com páginas
compartilhadas/desalinhadas ou lifetime externo, não é seguro aliasá-lo cegamente.
A versão mínima usa backing pertencente ao serviço desde a criação do contexto.
Importação futura exigiria contrato específico. Se não houver composição segura,
o contexto usa o modo convencional, sem alterar outro repositório neste trabalho.

Há um conflito real entre compatibilidade de ponteiros nativos baixos e capacidade:
uma janela inteira de 4 GiB não cabe abaixo de 2 GiB. Para consumidores que
ainda exijam ponteiros nativos de 31 bits, manter modo de capacidade limitada
com reserva baixa qualificada. Uma janela maior/alta precisa de qualificação
específica, não de remover a restrição e declarar compatibilidade.

Outra opção é backing Chip físico baixo com alias alto na janela da CPU e vista
convencional baixa exportada apenas ao consumidor Chip. Isso conserva bytes e
DMA elegível, mas adiciona uma tradução reversa explícita: `host_to_guest` já não
pode subtrair G de qualquer ponteiro exportado. Essa opção não é a base mínima
recomendada e não foi demonstrada para Rigel. Um componente pode exigir uma
vista CPU convencional sem exigir identidade física; cada contrato é qualificado
separadamente, sem mudar semântica/capacidade de chipset para acomodar o provedor.

### 7.1. O heap guest precisa participar

O TLSF nativo e o heap Amiga do m68kemu são allocators diferentes. Preservar o
primeiro não dispensa modificar o segundo. O provedor guest deve comprometer
payload, headers e páginas de metadados antes de tocar neles; só publica sucesso
após a cobrança nativa. Free lists mantêm seus headers residentes. Uma página
com um byte vivo, um header necessário ou pin não pode ser retirada.

O registro nativo de alocações guest existente pode ajudar, mas não substitui
contagem de vida útil por página/unidade. Scans que percorrem todo mem_size,
loaders, limpeza de segmentos, pools, stacks/Tasks compartilhadas e acessos a
free-list precisam de auditoria. Não se percorrem páginas ausentes por ponteiro
nativo. Handles/shadows mantêm sua precedência no mapa de endereços.

Guest AvailMem/LARGEST devem distinguir capacidade virtual compatível, Chip RAM
densa livre e backing Fast realmente obtenível sob o orçamento nativo. Não basta
anunciar C como RAM livre nem somar pools nativos sobrepostos. A resposta continua
advisory sob concorrência; AllocMem pode falhar posteriormente. A política deve
ser conservadora e compatível, não uma garantia de alocação futura por overcommit.

## 8. Interpretador, JIT e preservação do caminho de tradução

Escolher C e G uma vez evita redimensionar a base/size do domínio do engine a
cada novo compromisso físico. Cresce o backing, não a identidade dos offsets.
Porém **base+offset preservado não significa JIT/interpretador inalterados**:

- acessos válidos já backed podem continuar usando a mesma soma, sem lookup de
  ponteiro de segmento;
- buracos dentro da capacidade exigem validação de backing nos helpers, fetch,
  loads/stores e exportações; a política de acesso inválido deve conservar o
  comportamento guest definido, sem converter um erro guest em fault do AROS;
- o engine já tem flags por página para callbacks/código; reutilizar essa estrutura
  para validade é uma hipótese de integração, não prova de custo desprezível;
- antes de retirar/remapear código, todas as CPUs guest e execuções do engine
  pertinentes ficam quiescentes e os caches são invalidados; o kernel não executa
  callbacks do JIT sob lock nem conhece os objetos de contexto;
- buffers nativos vivos continuam pinados até sua conclusão efetiva.

Para reduzir a superfície inicial, comparar uma Fast RAM que cresce por extents
e retira apenas a cauda livre com uma Fast RAM que também retira páginas no meio.
A retirada pela cauda reduz buracos internos e churn de tabelas, mas pode reter
memória se uma única alocação alta continuar viva. Ela tampouco elimina as
exclusões CIA/custom/ROM ou a validação do limite comprometido. Medir esse
compromisso antes de assumir que a retirada arbitrária compensa.

Não recomendar um handler de page fault que faça AllocMem no primeiro acesso:
isso introduziria reentrância, atribuição de fault, locks e OOM em um caminho
novo. Compromisso explícito em guest AllocMem/loader é o recorte mínimo.
O custo de checagem de validade é parte do futuro benchmark, não pode ser omitido.

Para C estritamente abaixo de 2^32, uma janela fixa pode conservar o formato
base/size básico do engine, mas precisa negociar a nova semântica de validade.
Para um espaço lógico completo de 4 GiB, `ctx->mem_size`, endpoints/stack e
`M68KEngMap.size/ranges.hi` exigem capacidade exclusiva de 64 bits e interface
versionada. Guest byte addresses continuam de 32 bits. Os tamanhos uint32_t dos
mappers são atendidos por chamadas em chunks; não é obrigatório mudar esse ABI.

Nada disso permite tornar handles, MMIO ou reservas em RAM ordinária. Um programa
guest pode ter restrições de endereços adicionais. O teste JIT alto da A2 sustenta
somente seu domínio de 64 KiB, não a qualificação de todo m68kemu/Rigel em G alto.

## 9. Componentes e interfaces afetados

Os caminhos são da revisão de fonte inspecionada, para orientar um trabalho
futuro. A alocação de nomes/arquivos novos e o ABI final ainda requerem revisão.

| Componente | Mudança proposta | O que se reutiliza/preserva |
| --- | --- | --- |
| `rom/kernel/kernel.conf`, header de recurso e geração SDK | Novos contratos VM, caps/status/versão e descritores | Vetores existentes e chamadores antigos |
| Novo módulo interno de reserva/objetos em kernel.resource | Arena VA, registro de posse, transações, leases, extents e queries | Serviços Exec de sincronização e alocação de metadados |
| Bootstrap/initialização MMU e mapa nativo de cada port | Publicar região VA elegível, excluída dos mapas de boot/dispositivos e acessos legados | Configuração de largura VA e tabelas nativas |
| `rom/exec/memory_nommu.c`, `MemHeaderExt`, `rom/kernel/tlsf.c` | Adaptador interno alinhado/contabilizado e eventual query privada de cobrança; qualificar callback existente | MemList, locks, TLSF e unidades normais de free; sem redefinir os MemHeaders como páginas |
| x86_64 `arch/x86_64-pc/kernel/{mapglobal,unmapglobal}.c` e proteção | Guardas de posse, preparação/lifecycle de tabelas e caminho síncrono restrito do serviço | PTPool, lock de tabelas e shootdown existentes |
| AArch64 `arch/aarch64-native/kernel/{mapglobal,unmapglobal,mmu}.c` e boot | Guardas, preparação antes da região crítica, serialização SMP e completion/lifecycle qualificados | Walker, descritores e barreiras existentes |
| `rom/kernel/virtualtophysical.c` e overrides aplicáveis | Delegar regiões geridas à tradução conhecida pelo serviço | Comportamento legado fora da nova arena |
| Exec CachePreDMA/CachePostDMA e integração de drivers selecionados | Somente para perfil DMA: prefixos, cache, pins e falhas explícitas | Protocolo de I/O/cache e tradução de barramento da plataforma |
| m68kemu memory/intern/runtime/engine/bridges | Provedor, validade, vida útil, endpoints, heap/stacks/scans e exportação de spans | Endereços guest, Chip/Fast, handles/shadows e soma base+offset quando válida |
| m68kjit map/engine/translator/backends | Negociação de validade e invalidação; tamanho estendido quando necessário | Emissão base+offset e alocação de código/cache atuais onde compatíveis |
| Rigel/chipset e demais consumidores | Primeiro revisar seus contratos; adaptador só se necessário e autorizado depois | Capacidade, endereços e semântica de Chip RAM/DMA atuais |

## 10. Compatibilidade e manutenção

O serviço novo é opt-in. Não se redireciona AllocMem/FreeMem de aplicações antigas
para páginas esparsas nem se muda a regra de cobrança do TLSF. Plataformas sem
backend suportado e consumidores não negociados continuam no modo atual. Uma
falha nova de colisão de um raw mapper com a arena protegida é deliberada: não
se preserva a possibilidade de destruir uma janela alheia para manter sucesso.
Escolher uma arena sem colisões legítimas e testar drivers é parte da entrega.

Manter mecânica genérica no recurso e apenas detalhes de tabelas/cache/TLB no
backend evita um allocator VM diferente por aplicação. Caps são reais por alvo,
não um conjunto de stubs que retorna sucesso. Documentação, SDK, diagnósticos e
regressões acompanham a versão do serviço. Não adicionar agora uma hierarquia
de provedores, um VMM universal ou um processo daemon para fazer um mapa local.

A retenção de tabelas merece atenção especial na manutenção: o x86_64 atual
usa a propriedade de tabelas nunca retiradas em partes de seu planejamento.
Reclamar essas tabelas não é uma otimização isolada; requer revisar walkers e
sincronização dos dois ports. Um orçamento explícito/reutilização é menor em
escopo, mas tem custo residente reconhecido e pode limitar novas reservas.

O desenho não depende da ordem de bytes do host para interpretar memória guest.
Metadados internos usam ABI nativo; quaisquer estruturas públicas persistidas ou
compartilhadas precisam de formato definido. Não há nova qualificação big-endian
neste documento. Alterações futuras no ABI do engine não podem mover o prefixo
de uma interface ainda suportada sem negociação/versionamento.

## 11. Comparação com segmentação

| Propriedade | Janela nativa possuída e esparsa | Fast RAM segmentada/software | Chip densa + Fast: consequência |
| --- | --- | --- | --- |
| Serviço genérico AROS | Exige o núcleo de posse/commit/lifetime; útil além do emulador, mas sem consumidores adicionais medidos | Não é exigência do allocator segmentado básico | Pode escolher qualquer um dos provedores Fast |
| Endereço guest vivo | Offset estável | Número guest estável se segmentos nunca forem movidos/remapeados enquanto vivos | Preservado nos dois desenhos |
| Cálculo do endereço nativo | Soma base+offset para acesso válido | Lookup de banco/página/extent e soma local | Chip pode conservar caminho denso; Fast muda conforme o provedor |
| Validade de backing | Precisa validar buracos; não basta capacidade | Lookup pode fornecer presença e ponteiro juntos | Nenhum provedor torna acesso inválido automaticamente compatível |
| Span CPU cruzando páginas | Contíguo virtualmente, se inteiro backed/pinado | Não é inerentemente contíguo; precisa dividir, copiar ou obter vista temporária | Buffers Chip densos reduzem a superfície desse problema, não a eliminam para Fast |
| DMA | Nem contiguidade física nem tradução são automáticas; exige perfil qualificado/cópia | Bloco isolado convencional pode manter caminho identity; cruzar segmentos também precisa split/cópia | Sem promessa de zero-copy universal |
| Interpretador/JIT | Preserva a soma comum; acrescenta validade/lifetime e eventual ABI | Modifica tradução e potencialmente emissão/cache dos backends | Custos devem ser medidos com os mesmos programas |
| Falha/concorrência | Registro global, PTEs, rollback e shootdown | Menos mecanismos globais; sincronização de tabelas guest/spans continua necessária | Janela exige mais infraestrutura AROS; segmentação desloca trabalho ao consumidor |
| Contabilização | Native backing + metadados VM/PTE/JIT | Native blocos + tabelas software/JIT/cópias | Ambos preservam TLSF e podem devolver unidades independentes |
| Pressão/fragmentação | VA finita global; dados não precisam de contiguidade física | Não exige grande VA livre; segmentos e buffers maiores podem sofrer fragmentação/cópias | Chip densa mantém um piso físico fixo |
| Portabilidade/manutenção | Backend MMU por alvo; contrato genérico evita duplicação entre aplicações | Menos dependência MMU, mais trabalho em interpretador/JIT/bridges de cada consumidor | Não há vencedor de manutenção demonstrado |

A janela é atraente para conservar os acessos e spans existentes, mas custa
infraestrutura e metadados globais. A segmentação é atraente para não depender
dessa infraestrutura, mas seu lookup não é gratuito e pode exigir cópias. Uma
Chip RAM fixa não resolve sozinha os acessos Fast dos engines nem os ponteiros
nativos que cruzam segmentos. Nenhuma das duas teve seu provedor completo
medido; esta proposta não seleciona um vencedor de desempenho.

## 12. Modelo de custo e complexidade estimada

Separar custo fixo e proporcional ao uso:

- fixo do consumidor: região baixa/Chip e reservas compatíveis, stacks necessárias,
  objeto/janela e custo inicial de engine;
- proporcional: unidades brutas de backing Fast, headers/pins vivos, metadados
  de extents e tabelas nativas/software efetivamente necessárias;
- retido: cache/tabelas mantidas após liberar payload, com teto e atribuição explícitos.

Em A2, a primeira divisão reteve 8 KiB em ambos os alvos e o cache executável do
probe JIT passou de 1 a 2 MiB para uma vista guest de 64 KiB. Não usar esses
probes como ganho de aplicação ou tempo de hardware. Os números abaixo são
**modelos aritméticos**, não medições novas:

| Modelo para 4 GiB lógicos, páginas de 4 KiB | Custo condicionado |
| --- | --- |
| Vetor software plano com ponteiro de 8 bytes por página | 8 MiB antes de payload |
| Diretório software 10/10/12 | 8 KiB de raiz + 8 KiB por região guest de 4 MiB populada, sem outros metadados |
| Flags atuais do engine a um byte por página, se ABI estendido | 1 MiB por domínio; bitmaps extras podem acrescentar custo |
| Tabelas nativas folhas se cada região de 2 MiB exigir tabela pequena | 2048 tabelas: 8 MiB de PTEs, ou 16 MiB de alocações brutas na política atual de 8 KiB/tabela, mais níveis superiores |

Reserva sozinha não deve construir todas essas folhas. Alocação sob demanda,
compartilhamento de tabelas e blocos grandes mudam o custo; não prometer o melhor
caso. Não é necessário estrear em 4 GiB: uma capacidade compatível menor reduz
a superfície de auditoria, sem mudar a separação entre reserva e backing.

Estimativa preliminar de engenharia, **não medição nem compromisso de entrega**:
um engenheiro experiente em Exec/MMU, ambientes e toolchains já existentes,
sem drivers novos nem promoção de SDK. Faixas incluem implementação e revisão
local; hardware, espera de revisão upstream e dependências imprevistas não estão
incluídos. Uma prova monoalvo pequena não equivaleria a este contrato de sistema.

| Frente futura | Complexidade | Dias de engenharia estimados | Principal incerteza |
| --- | --- | --- | --- |
| Fechar contratos/ABI e política de arena | Média | 2–4 | Restrições dos ports e consumidores |
| Registro VA e exclusão de mapeadores/boot | Alta | 5–9 | Caminhos internos/driver que escapem da guarda |
| Adaptador TLSF alinhado/charge | Média | 2–4 | Bordas e locking do callback existente |
| Objeto, extents, transações, pins e orçamento | Alta | 7–12 | Falha parcial e recuperação/quarentena |
| Backend x86_64 | Média–alta | 4–7 | Preflight e completion sem violar regras IPI |
| Backend AArch64 | Alta | 5–9 | Serialização, caches e SMP ainda não qualificados para este serviço |
| Perfil DMA/interop legado selecionado | Alta | 4–8 | Drivers, lifetime e restrições de dispositivo |
| Qualificação, injeção de falha, SDK/docs | Alta | 8–14 | Cobertura de concorrência e longas sequências |

Total aritmético dessas frentes: **37–67 dias de engenharia**; perfil CPU sem a
frente DMA: **33–59**. Não são semanas corridas garantidas. Recuperação geral de
page tables, swap ou processo VM não fazem parte dessa estimativa.

Integração do consumidor é adicional: estimativa de **16–31 dias** para heap/
provider/endpoints (5–9), validade/invalidação/ABI de engine (4–8), spans/Chip/
bridges (3–6) e regressões de integração (4–8), com incerteza alta. Ela não inclui
qualificação de um espaço guest completo de 4 GiB nem todos os aplicativos ou
hardware. A alternativa segmentada elimina parte da frente AROS, mas não possui
estimativa equivalente confiável antes de fechar custos/contratos dos backends;
não a declarar barata por omitir esse trabalho.

## 13. Qualificação futura e decisões para avaliação

Não repetir a A2 para demonstrar novamente associação privada de duas páginas,
retorno de donors ou execução básica do engine. Um futuro trabalho, **se
autorizado**, deve testar apenas o novo contrato e regressões justificadas:

1. reserva de janela realmente sem payload, colisões/limites/canonicidade e guardas
   contra raw maps; nova evidência que a A2 não podia obter;
2. commit/zero/backing contabilizado e falhas em cada etapa, incluindo falta de
   metadados e rollback; estado observável correto e orçamento retido explícito;
3. leases concorrentes, decommit/release ocupado, completion e reutilização em
   CPUs diferentes nos dois ports, porque a A2 tinha um chamador de aliases;
4. muitas reservas distintas/criação/destruição para medir o teto de tabelas,
   porque estabilidade dentro da mesma tabela não testa esse crescimento;
5. regressões de mapas/proteção/BARs e allocator nos componentes efetivamente
   alterados; alinhamento é nova entrada interna, não repetição do AllocMem comum;
6. antes de m68kemu/JIT: fechar validade, pins e ABI; depois comparar o mesmo
   conjunto de workloads/limites entre baseline, janela e segmentação, incluindo
   código remapeado, buffers, Chip/Fast, falhas e custos de metadados;
7. DMA somente com dispositivos/caminhos e conclusão/cache qualificados; demais
   clientes usam cópia/modo convencional, sem claim de suporte genérico.

Decisões solicitadas ao proprietário, para avaliação posterior e não para
execução nesta entrega: adequação de um serviço genérico opt-in; arena VA
dedicada versus outro proprietário global revisado; perfil CPU inicial; política
de retenção com teto; capacidade e modo de compatibilidade inicial do m68kemu;
e qual comparação futura com segmentação justificaria seu custo.

**Ponto de parada:** documento e README atualizados, evidência antiga preservada.
Nenhum kernel, TLSF, MMU, m68kemu, JIT ou Rigel foi modificado. Nenhum experimento
foi repetido. Não há implementação R2, ABI aprovado ou PR upstream autorizado.
