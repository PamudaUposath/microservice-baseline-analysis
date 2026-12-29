# Steps
PS E:\All Projects\GitHub_Projects\microservice-baseline-analysis> git clone https://github.com/phamquiluan/RCAEval.git                                               
Cloning into 'RCAEval'...
remote: Enumerating objects: 3252, done.
remote: Counting objects: 100% (1172/1172), done.
remote: Compressing objects: 100% (287/287), done.
remote: Total 3252 (delta 995), reused 918 (delta 885), pack-reused 2080 (from 1)
Receiving objects: 100% (3252/3252), 4.67 MiB | 955.00 KiB/s, done.
Resolving deltas: 100% (1999/1999), done.
PS E:\All Projects\GitHub_Projects\microservice-baseline-analysis> 
 *  History restored 

PS E:\All Projects\GitHub_Projects\microservice-baseline-analysis> python -m pip install --upgrade huggingface_hub
Collecting hf-xet<2.0.0,>=1.8.0 (from huggingface_hub)
  Downloading hf_xet-1.8.2-cp38-abi3-win_amd64.whl.metadata (4.9 kB))
Collecting httpx2<3,>=2.0.0 (from huggingface_hub)ub)
  Downloading httpx2-2.18.4-py3-none-any.whl.metadata (11 kB)
Requirement already satisfied: packaging>=20.9 in C:\Python\Lib\site-packages (from huggingface_hub) (26.3)
Requirement already satisfied: pyyaml>=5.1 in C:\Python\Lib\site-packages (from huggingface_hub) (6.0.3)
Collecting tqdm>=4.42.1 (from huggingface_hub)hub)
  Downloading tqdm-4.70.2-py3-none-any.whl.metadata (57 kB) kB)
Requirement already satisfied: typing-extensions>=4.1.0 in C:\Python\Lib\site-packages (from huggingface_hub) (4.16.0)
Collecting anyio>=4.10 (from httpx2<3,>=2.0.0->huggingface_hub)
  Downloading anyio-4.16.0-py3-none-any.whl.metadata (4.7 kB)
Collecting httpcore2==2.18.4 (from httpx2<3,>=2.0.0->huggingface_hub)
  Downloading httpcore2-2.18.4-py3-none-any.whl.metadata (32 kB)
Requirement already satisfied: idna>=3.18 in C:\Python\Lib\site-packages (from httpx2<3,>=2.0.0->huggingface_hub) (3.20)
Collecting truststore>=0.10 (from httpx2<3,>=2.0.0->huggingface_hub)
  Downloading truststore-0.10.5-py3-none-any.whl.metadata (4.5 kB)
Collecting h11>=0.16 (from httpcore2==2.18.4->httpx2<3,>=2.0.0->huggingface_hub)
  Downloading h11-0.16.0-py3-none-any.whl.metadata (8.3 kB)
Requirement already satisfied: colorama in C:\Python\Lib\site-packages (from tqdm>=4.42.1->huggingface_hub) (0.4.6)
Downloading huggingface_hub-2.8.0-py3-none-any.whl (874 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 874.9/874.9 kB 633.2 kB/s  0:00:01
Downloading click-8.5.1-py3-none-any.whl (126 kB)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 4.1/4.1 MB 671.8 kB/s  0:00:06
Downloading httpx2-2.18.4-py3-none-any.whl (100 kB) MB ? eta -:--:--
Downloading httpcore2-2.18.4-py3-none-any.whl (88 kB)
Downloading anyio-4.16.0-py3-none-any.whl (134 kB)
Downloading filelock-4.7.0-py3-none-any.whl (250 kB)
Downloading fsspec-2026.9.0-py3-none-any.whl (221 kB)
Downloading h11-0.16.0-py3-none-any.whl (37 kB)
Downloading tqdm-4.70.2-py3-none-any.whl (80 kB)
Downloading truststore-0.10.5-py3-none-any.whl (19 kB)
Installing collected packages: truststore, tqdm, hf-xet, h11, fsspec, filelock, click, anyio, httpcore2, httpx2, huggingface_hub
Successfully installed anyio-4.16.0 click-8.5.1 filelock-4.7.0 fsspec-2026.9.0 h11-0.16.0 hf-xet-1.8.2 httpcore2-2.18.4 httpx2-2.18.4 huggingface_hub-2.8.0 tqdm-4.70.2 truststore-0.10.5

[notice] A new release of pip is available: 26.2.1 -> 26.3.1
[notice] To update, run: python.exe -m pip install --upgrade pip
PS E:\All Projects\GitHub_Projects\microservice-baseline-analysis> hf download phamquiluan/RCAEval --repo-type dataset --local-dir data/raw/RCAEval
Downloading bytes:                                                                                                              |  0.00B            Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.            
Fetching 2080 files: 100%|████████████████████████████████████████████████████████████████████████████████████| 2080/2080 [1:34:34<00:00,  2.73s/it]
Download complete: █████████████████████████████████████████████████████████████████████████████████████████████████████████████| 3.37GB,  704kB/s  ✓ Downloadedion complete: 100%|█████████████████████████████████████████████████████████████████████████████████████████| 3.44GB / 3.44GB, 1.48MB/s  
  path: E:\All Projects\GitHub_Projects\microservice-baseline-analysis\data\raw\RCAEval
Download complete: █████████████████████████████████████████████████████████████████████████████████████████████████████████████| 3.37GB,  704kB/s  
Reconstruction complete: 100%|█████████████████████████████████████████████████████████████████████████████████████████| 3.44GB / 3.44GB, 1.48MB/s  
PS E:\All Projects\GitHub_Projects\microservice-baseline-analysis> 