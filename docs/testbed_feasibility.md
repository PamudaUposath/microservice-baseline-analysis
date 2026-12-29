# Simulator feasibility, Week 01 (check only)

Nothing was installed or started. The proposal, as described by the student, says that the study needs no new Kubernetes deployment. This is optional supporting work and **needs supervisor approval**.

## This computer

| Item | Found |
|---|---|
| CPU | Intel Core i5-13450HX, 10 cores, 16 threads |
| RAM | 15.7 GB, only 2.1 GB free at the time of the check |
| Free disk space | C: 161.9 GB, D: 36.7 GB, E: 114.4 GB |
| Virtualisation | Working: a hypervisor is active and WSL 2 is running |
| Docker | Docker Desktop, engine 29.9.3, 16 CPUs and 7.6 GiB of memory available |
| Kubernetes | `kubectl` is present, but no cluster is configured |

Ten containers from other work were running. **Memory is the main limit**, so other containers would have to be stopped during an experiment.

## Options

| | Online Boutique | Robot Shop | Small custom application |
|---|---|---|---|
| Hardware | Docker Desktop guide: at least 3 CPUs, 6.0 GiB memory and 32 GB disk | No minimum found in its README | Low, but not measured |
| Setup effort | Medium to high: needs a local Kubernetes cluster | Low to medium: supports Docker Compose | High: it must be written and tested |
| Traffic | Load generator included | Load generator included | Must be written |
| Monitoring | Container CPU and memory need extra tools. Latency can come from a service mesh such as Istio | Cart and payment have Prometheus endpoints. Others need extra tools | Full control |
| Fault injection | Not built in for these faults; needs an extra tool | Not confirmed | Must be written |
| Match with RCAEval | **Direct:** one of its three applications | None | None |
| Maintenance | Active, last push December 2026 | **Repository archived**, last push May 2026 | By the student |

Sources, read on 30 December 2026: README and development guide of `GoogleCloudPlatform/microservices-demo`; README and repository status of `instana/robot-shop`. Setup effort is a judgement and was not tested.

## Recommendation

If the supervisor approves, use **Online Boutique**. It is the only option that matches RCAEval, and this computer meets its published minimum, with little memory to spare. If it does not run reliably, stop the simulator and continue the main study.

## Proposed architecture

```text
PROPOSED - not built

 Load generator --> Online Boutique (local Kubernetes in Docker Desktop)
                        ^              |
                        |              v
                 Fault injector    Metrics collector (CPU, memory, latency)
                 (CPU, delay)          |
                        |              v
                        +--------> One table per run + injection time
                                   (kept separate from RCAEval)
```

## Not confirmed

- Whether Online Boutique and monitoring fit together in 7.6 GiB
- The memory a service mesh and a metrics collector need
- Which fault injection tool works in Docker Desktop on Windows
- Whether metric names and update rates would match RCAEval
