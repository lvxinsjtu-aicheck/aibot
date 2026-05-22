# Dev Container

This setup supports two local workflows:

1) VS Code Remote - Containers (attach directly)
2) Remote-SSH into the container (optional)

## Remote - Containers
- Build and open in container using VS Code.
- The workspace mounts to /workspace.

## Remote-SSH (optional)
- The image includes openssh-server but does not auto-start it.
- To enable SSH, run the container with a command that starts sshd.

## Standard VPS workflow
1) Use VS Code Remote - SSH to connect to your VPS host.
2) On the VPS, open this repo folder.
3) Run "Dev Containers: Reopen in Container" to attach to the Docker container.

Notes:
- Remote - Containers only talks to the Docker daemon on the current machine.
- That is why you must first connect to the VPS via SSH.

## VPS helper script
Use the helper script to rebuild the container on the VPS:

```bash
bash app/scripts/vps_reopen_container.sh
```
