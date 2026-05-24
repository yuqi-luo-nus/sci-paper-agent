import certifi
import requests
import ssl

print("=" * 60)
print("Python SSL / PubMed Test")
print("=" * 60)

print("OpenSSL Version:")
print(ssl.OPENSSL_VERSION)

print("\nCertifi CA Path:")
print(certifi.where())

print("\nRequests Version:")
print(requests.__version__)

url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"

params = {
    "db": "pubmed",
    "term": "rotator cuff repair tendon healing",
    "retmode": "json",
    "retmax": 3,
}

print("\nSending request to PubMed...")

try:
    r = requests.get(
        url,
        params=params,
        timeout=30,
        verify=certifi.where(),
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        },
    )

    print("\nSTATUS CODE:", r.status_code)

    print("\nResponse Preview:")
    print(r.text[:1000])

    if r.status_code == 200:
        print("\nPubMed HTTPS request SUCCESS")
    else:
        print("\nHTTP request returned non-200")

except Exception as e:
    print("\nERROR:")
    print(type(e).__name__)
    print(str(e))
