import requests
import re
import os
from bs4 import BeautifulSoup

headers = {
    "user-agent": "Mozilla/5.0 (Linux; Android 12; 22021211RC Build/SKQ1.211006.001) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.6998.135 Mobile Safari/537.36",
}
session = requests.session()
session.headers.update(headers)

DOMAIN_FILE = "domain.txt"

def is_valid_domain(domain):
    if not domain:
        return False
    pattern = r'^([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}$'
    if re.match(pattern, domain):
        if '..' in domain or domain.startswith('-') or domain.endswith('-'):
            return False
        return True
    return False

def save_domain(domain):
    try:
        with open(DOMAIN_FILE, 'w', encoding='utf-8') as f:
            f.write(domain)
        try:
            os.system('git config --local user.name "github-actions[bot]" >/dev/null 2>&1')
            os.system('git config --local user.email "github-actions[bot]@users.noreply.github.com" >/dev/null 2>&1')
            if os.system(f'git add {DOMAIN_FILE} >/dev/null 2>&1') == 0:
                os.system('git commit -m "更新" >/dev/null 2>&1')
                os.system('git pull --quiet --rebase')
                os.system('git push --quiet --force-with-lease')
        except Exception as e:
            return False
        return domain
    except Exception as e:
        return False

def load_domain():
    try:
        if os.path.exists(DOMAIN_FILE):
            with open(DOMAIN_FILE, 'r', encoding='utf-8') as f:
                domain = f.read().strip()
                if domain and is_valid_domain(domain):
                    return domain
                else:
                    return None
        else:
            return None
    except Exception as e:
        return None

def process_domain_workflow():
    saved_domain = load_domain()
    if not saved_domain:
        return False, "未找到已保存的域名"
    target_url = f"http://{saved_domain}"
    try:
        resp = session.get(target_url, timeout=10)
        resp.encoding = resp.apparent_encoding
        if resp.status_code != 200:
            return False, f"请求失败，状态码: {resp.status_code}"
        new_domain = re.search(r'root\s*=\s*["\'](.*?)["\']', resp.text).group(1)
        if not new_domain or not is_valid_domain(new_domain):
            return False, "flash-text 中未解析到合法域名"
        if not save_domain(new_domain):
            return False, "新域名解析成功，但保存失败"
        return True, new_domain
    except requests.exceptions.Timeout:
        return False, "请求超时"
    except requests.exceptions.RequestException as e:
        return False, f"网络请求异常: {e}"
    except Exception as e:
        return False, f"未知错误: {e}"

if __name__ == "__main__":
    state, data = process_domain_workflow()
    if state:
        print("成功提取域名:", data)
    else:
        print("失败原因:", data)
        exit(1)
