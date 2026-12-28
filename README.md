# CampusHub
A small stateless Flask website with JSON sample data.

## Structure
    campushub/
      app.py             routes
      requirements.txt
      setup_azure.sh     server setup
      data/              JSON files
      templates/         HTML pages
      static/            CSS and JavaScript

Routes: `/`, `/courses`, `/announcements`, `/students`, `/contact`, `/status`, `/health`, `/server-info`

## Features
Home page statistics, course and announcement search with filters, a sortable student directory,
form validation, a cloud status page with a load balancing test, and a custom 404 page.

## Run on Windows
1. Install Python 3 from python.org and tick **Add python.exe to PATH**.
2. Install VS Code and the **Python** extension by Microsoft.
3. Unzip the project, then in VS Code choose File > Open Folder > `campushub`.
4. Open Terminal > New Terminal and run:

        py -m venv .venv
        .venv\Scripts\python -m pip install -r requirements.txt
        .venv\Scripts\python app.py

5. Open http://127.0.0.1:5000. Press Ctrl+C to stop.

## Deploy on an Azure Ubuntu VM
1. In the Azure portal choose Virtual machines > Create. Use a new resource group `campushub-rg`,
   image Ubuntu Server 24.04 LTS, a small size such as B1s (or another your subscription offers),
   username `azureuser`, SSH public key authentication, and allow inbound ports **22 and 80**.
2. Download the `.pem` key when asked and copy the VM's public IP.
3. In Windows PowerShell, from the folder holding `campushub.zip` (change the key path and IP):

        scp -i C:\path\key.pem campushub.zip azureuser@VM_IP:~
        ssh -i C:\path\key.pem azureuser@VM_IP

4. On the VM:

        sudo apt-get update && sudo apt-get install -y unzip
        unzip campushub.zip
        cd campushub
        bash setup_azure.sh

5. Visit `http://VM_IP`, `http://VM_IP/health` and `http://VM_IP/server-info`.

Logs (including contact messages): `sudo journalctl -u campushub -f`

## Load balancing demo (optional)
Deploy the same zip on two VMs with different names, in the same virtual network. Add both to the
backend pool of an Azure Load Balancer, with an HTTP health probe on port 80, path `/health`, and a
rule from port 80 to port 80. Open `http://LOAD_BALANCER_IP/server-info` from different clients or
run `curl` repeatedly: the hostname shows which VM answered. A browser may keep reaching the same VM.

## Notes
- Contact messages are only logged on the server that received them; they are not emailed or stored in a database.
- The site uses plain HTTP and sample data. Do not enter real personal information.
- VMs, public IPs and load balancers use credit. Delete the resource group after your demo.


## Project Objective

CampusHub is a Cloud Computing course project demonstrating
Git version control, Docker containerization, Jenkins,
GitHub Actions, and automated deployment to Microsoft Azure.