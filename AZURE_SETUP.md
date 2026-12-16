# Azure VM setup

One-time setup of the Linux VM that runs backend-cloud. After this, every
release is deployed automatically by the `CD Azure VM` workflow.

## 1. Create the VM (Azure portal)

**Virtual machines -> Create -> Azure virtual machine**

| Setting | Value |
|---|---|
| Resource group | new: `ee471-mp4` (deleting it later deletes everything) |
| Virtual machine name | `backend-cloud-vm` |
| Region | the closest one that offers the size below, e.g. West Europe |
| Image | Ubuntu Server 24.04 LTS - x64 Gen2 |
| Size | `Standard_B1s` (1 vCPU, 1 GiB) or `Standard_B2ats_v2`: a standard low-tier size |
| Authentication type | SSH public key, username `azureuser`, new key pair (download the `.pem` file) |
| Public inbound ports | Allow selected ports: SSH (22) |
| OS disk | Standard SSD, default size |

**Review + create -> Create**, download the private key, then open the VM page
and copy its **Public IP address**.

## 2. Open the app's port

VM page -> **Networking -> Network settings -> Create port rule -> Inbound port rule**:

| Setting | Value |
|---|---|
| Destination port ranges | `8000` |
| Protocol | TCP |
| Action | Allow |
| Name | `backend-cloud-8000` |

## 3. Install Docker (SSH into the VM)

```bash
ssh -i backend-cloud-vm_key.pem azureuser@<VM-IP>

sudo apt update
sudo apt install -y docker.io
sudo usermod -aG docker azureuser   # run docker without sudo
exit                                # log out and in again for the group to apply
```

On a 1 GiB VM, add swap so Docker builds do not run out of memory:

```bash
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

## 4. Install the self-hosted runner (like Week 11, but on the VM)

GitHub repo -> **Settings -> Actions -> Runners -> New self-hosted runner -> Linux x64**,
and run the commands it shows on the VM (download, `./config.sh --url ... --token ...`).
Accept the default labels (`self-hosted`, `Linux`, `X64`).

Then install it as a service, so it keeps running after you log out and
after a reboot:

```bash
cd ~/actions-runner
sudo ./svc.sh install azureuser
sudo ./svc.sh start
sudo ./svc.sh status
```

The runner page on GitHub should now show the runner as **Idle**.

## 5. Repository secret

The versioning workflow needs the `GH_TOKEN` secret (a personal access token
with `repo` scope), as in Week 11:
**Settings -> Secrets and variables -> Actions -> New repository secret**.

## 6. Check

```bash
curl http://<VM-IP>:8000/                      # {"service": "backend-cloud", "version": "..."}
docker ps                                      # the backend-cloud container
docker logs -f backend-cloud                   # live log of every request
```

## When the assignment is graded: clean up

Delete the resource group `ee471-mp4` (**Resource groups -> ee471-mp4 -> Delete
resource group**). This deletes the VM, its disk, IP address and network, so
nothing keeps costing credit. Stopping the VM only stops the compute cost; the
disk and public IP are still billed.
