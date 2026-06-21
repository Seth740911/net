.class public Lcom/seth/shangwei/MainActivity;
.super Landroid/app/Activity;
.source "MainActivity.java"


# static fields
.field private static final HOME_URL:Ljava/lang/String; = "http://localhost"

.field private static final HOST_LAN:Ljava/lang/String; = "192.168.0.10"

.field private static final HOST_TUNNEL:Ljava/lang/String; = "tunnel.sethshi.xyz"

.field private static final HOST_WAN:Ljava/lang/String; = "tunnel.sethshi.xyz"


# instance fields
.field private _backOnce:Z

.field private _lastLaunch:Ljava/lang/String;

.field private _onLauncher:Z

.field private customView:Landroid/view/View;

.field private customViewCallback:Landroid/webkit/WebChromeClient$CustomViewCallback;

.field private root:Landroid/widget/FrameLayout;

.field private webView:Landroid/webkit/WebView;


# direct methods
.method public constructor <init>()V
    .locals 1

    invoke-direct {p0}, Landroid/app/Activity;-><init>()V

    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/seth/shangwei/MainActivity;->_onLauncher:Z

    iput-boolean v0, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    const-string v0, ""

    iput-object v0, p0, Lcom/seth/shangwei/MainActivity;->_lastLaunch:Ljava/lang/String;

    return-void
.end method

.method public _pickStartUrl()Ljava/lang/String;
    .locals 5

    # ========================================
    # Probe 1: LAN HTTP connectivity check
    # HTTP HEAD to 192.168.0.10:{PORT}/  (500ms timeout)
    # If reachable → return http://192.168.0.10:{PORT}{PREFIX}/
    # ========================================
    :try_start_0
    new-instance v0, Ljava/lang/StringBuilder;
    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "http://192.168.0.10:"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    sget v1, Lcom/seth/shangwei/SVWVC;->LAN_PORT:I
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    move-result-object v0

    const-string v1, "/"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0

    .line 58
    new-instance v1, Ljava/net/URL;
    invoke-direct {v1, v0}, Ljava/net/URL;-><init>(Ljava/lang/String;)V

    invoke-virtual {v1}, Ljava/net/URL;->openConnection()Ljava/net/URLConnection;
    move-result-object v1

    check-cast v1, Ljava/net/HttpURLConnection;

    const/16 v2, 0x1f4
    invoke-virtual {v1, v2}, Ljava/net/HttpURLConnection;->setConnectTimeout(I)V

    invoke-virtual {v1, v2}, Ljava/net/HttpURLConnection;->setReadTimeout(I)V

    const-string v2, "HEAD"
    invoke-virtual {v1, v2}, Ljava/net/HttpURLConnection;->setRequestMethod(Ljava/lang/String;)V

    .line 59
    invoke-virtual {v1}, Ljava/net/HttpURLConnection;->getResponseCode()I

    invoke-virtual {v1}, Ljava/net/HttpURLConnection;->disconnect()V

    .line 61
    new-instance v0, Ljava/lang/StringBuilder;
    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "http://192.168.0.10:"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    sget v1, Lcom/seth/shangwei/SVWVC;->LAN_PORT:I
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    move-result-object v0

    sget-object v1, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0

    return-object v0
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :try_end_0

    # ========================================
    # Probe 2: IPv6 via DoH (dns.alidns.com)
    # Resolve sethshi.dynv6.net AAAA
    # If IPv6 found → return http://[{ipv6}]:{PORT}{PREFIX}/
    # ========================================
    invoke-direct {p0}, Lcom/seth/shangwei/MainActivity;->_resolveIPv6()Ljava/lang/String;
    move-result-object v0

    if-eqz v0, :tunnel

    .line 66
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "http://["
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v1

    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    const-string v1, "]:8051"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    sget-object v1, Lcom/seth/shangwei/SVWVC;->SERVICE_PREFIX:Ljava/lang/String;
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    const-string v1, "/"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0

    return-object v0

    # ========================================
    # Probe 3: Tunnel fallback
    # https://tunnel.sethshi.xyz{PREFIX}/
    # ========================================
    :tunnel
    new-instance v0, Ljava/lang/StringBuilder;
    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "https://tunnel.sethshi.xyz"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    sget-object v1, Lcom/seth/shangwei/SVWVC;->SERVICE_PREFIX:Ljava/lang/String;
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    const-string v1, "/"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0

    return-object v0
.end method

.method private _resolveIPv6()Ljava/lang/String;
    .locals 7

    const-string v0, "\""

    const-string v1, "\"data\""

    :try_start_0
    new-instance v2, Ljava/net/URL;

    const-string v3, "https://dns.alidns.com/resolve?name=sethshi.dynv6.net&type=AAAA"

    invoke-direct {v2, v3}, Ljava/net/URL;-><init>(Ljava/lang/String;)V

    .line 80
    invoke-virtual {v2}, Ljava/net/URL;->openConnection()Ljava/net/URLConnection;
    move-result-object v2

    check-cast v2, Ljava/net/HttpURLConnection;

    .line 81
    const/16 v3, 0x1388

    invoke-virtual {v2, v3}, Ljava/net/HttpURLConnection;->setConnectTimeout(I)V

    .line 82
    invoke-virtual {v2, v3}, Ljava/net/HttpURLConnection;->setReadTimeout(I)V

    .line 83
    invoke-virtual {v2}, Ljava/net/HttpURLConnection;->getInputStream()Ljava/io/InputStream;
    move-result-object v3

    .line 84
    const/16 v4, 0x1000

    new-array v4, v4, [B

    .line 85
    invoke-virtual {v3, v4}, Ljava/io/InputStream;->read([B)I
    move-result v5

    .line 86
    invoke-virtual {v3}, Ljava/io/InputStream;->close()V

    .line 87
    invoke-virtual {v2}, Ljava/net/HttpURLConnection;->disconnect()V

    .line 88
    if-lez v5, :cond_1

    .line 89
    new-instance v2, Ljava/lang/String;

    const/4 v3, 0x0

    const-string v6, "UTF-8"

    invoke-direct {v2, v4, v3, v5, v6}, Ljava/lang/String;-><init>([BIILjava/lang/String;)V

    .line 91
    invoke-virtual {v2, v1}, Ljava/lang/String;->indexOf(Ljava/lang/String;)I
    move-result v3

    .line 92
    :goto_0
    if-lez v3, :cond_1

    .line 93
    add-int/lit8 v4, v3, 0x6

    invoke-virtual {v2, v0, v4}, Ljava/lang/String;->indexOf(Ljava/lang/String;I)I
    move-result v4

    add-int/lit8 v4, v4, 0x1

    .line 94
    invoke-virtual {v2, v0, v4}, Ljava/lang/String;->indexOf(Ljava/lang/String;I)I
    move-result v5

    .line 95
    if-lez v4, :cond_0

    if-le v5, v4, :cond_0

    .line 96
    invoke-virtual {v2, v4, v5}, Ljava/lang/String;->substring(II)Ljava/lang/String;
    move-result-object v4

    .line 97
    const-string v5, ":"

    invoke-virtual {v4, v5}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
    move-result v5

    if-eqz v5, :cond_0

    invoke-virtual {v4}, Ljava/lang/String;->length()I
    move-result v5

    const/16 v6, 0xa

    if-le v5, v6, :cond_0

    .line 98
    return-object v4

    .line 101
    :cond_0
    add-int/lit8 v3, v3, 0x1

    invoke-virtual {v2, v1, v3}, Ljava/lang/String;->indexOf(Ljava/lang/String;I)I
    move-result v3

    .line 102
    goto :goto_0

    .line 104
    :catch_0
    :cond_1
    nop

    .line 105
    const/4 v0, 0x0

    return-object v0
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0
.end method


# virtual methods
.method getCV()Landroid/view/View;
    .locals 1

    .line 124
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->customView:Landroid/view/View;

    return-object v0
.end method

.method getCVCB()Landroid/webkit/WebChromeClient$CustomViewCallback;
    .locals 1

    .line 126
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->customViewCallback:Landroid/webkit/WebChromeClient$CustomViewCallback;

    return-object v0
.end method

.method getLastLaunch()Ljava/lang/String;
    .locals 1

    .line 132
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->_lastLaunch:Ljava/lang/String;

    return-object v0
.end method

.method getRoot()Landroid/widget/FrameLayout;
    .locals 1

    .line 127
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->root:Landroid/widget/FrameLayout;

    return-object v0
.end method

.method getWV()Landroid/webkit/WebView;
    .locals 1

    .line 128
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    return-object v0
.end method

.method leaveLauncher()V
    .locals 1

    .line 133
    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/seth/shangwei/MainActivity;->_onLauncher:Z

    iput-boolean v0, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    return-void
.end method

.method makeLauncherHtml()Ljava/lang/String;
    .locals 1

    .line 136
    const-string v0, "<!DOCTYPE html>\n<html><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no\">\n<title>\u5c1a\u552f</title>\n<style>\n* { margin:0; padding:0; box-sizing:border-box; }\nbody {\n  background: #0a0a0f;\n  color: #e0e0e0;\n  font-family: -apple-system, \'Segoe UI\', Roboto, sans-serif;\n  min-height: 100vh;\n  display: flex;\n  flex-direction: column;\n  align-items: center;\n  padding: 40px 20px;\n}\n.header {\n  text-align: center;\n  margin-bottom: 40px;\n}\n.header h1 {\n  font-size: 36px;\n  font-weight: 700;\n  background: linear-gradient(135deg, #e84393, #6c5ce7, #00b894);\n  -webkit-background-clip: text;\n  -webkit-text-fill-color: transparent;\n  background-clip: text;\n}\n.header .sub {\n  font-size: 14px;\n  color: #666;\n  letter-spacing: 4px;\n  margin-top: 8px;\n}\n.grid {\n  display: -webkit-flex;\n  display: flex;\n  -webkit-flex-wrap: wrap;\n  flex-wrap: wrap;\n  max-width: 880px;\n  width: 100%;\n}\n.card {\n  background: rgba(255,255,255,0.05);\n  border: 1px solid rgba(255,255,255,0.08);\n  border-radius: 16px;\n  padding: 20px;\n  display: -webkit-flex;\n  display: flex;\n  -webkit-align-items: center;\n  align-items: center;\n  -webkit-box-sizing: border-box;\n  box-sizing: border-box;\n  width: calc(50% - 10px);\n  margin: 0 10px 20px 0;\n  cursor: pointer;\n  transition: all 0.2s;\n  backdrop-filter: blur(10px);\n}\n.card:hover, .card:focus {\n  background: rgba(255,255,255,0.1);\n  border-color: rgba(255,255,255,0.2);\n  transform: translateY(-2px);\n}\n.icon-block {\n  width: 72px;\n  height: 72px;\n  border-radius: 16px;\n  display: flex;\n  align-items: center;\n  justify-content: center;\n  flex-shrink: 0;\n}\n.symbol {\n  font-size: 36px;\n}\n.info {\n  flex: 1;\n}\n.name {\n  font-size: 20px;\n  font-weight: 600;\n  color: #fff;\n}\n.code {\n  font-size: 13px;\n  color: #888;\n  margin-top: 4px;\n  letter-spacing: 2px;\n}\n\n</style>\n</head><body>\n<div class=\"header\">\n  <h1>\u5c1a\u552f</h1>\n  <div class=\"sub\">SHANGWEI</div>\n</div>\n<div class=\"grid\">\n<div class=\"card\" onclick=\"launch(\'gl\')\">\n  <div class=\"icon-block\" style=\"background:linear-gradient(135deg,#fd79a8,#e84393)\">\n    <span class=\"symbol\">\ud83c\udfa8</span>\n  </div>\n  <div class=\"info\">\n    <div class=\"name\">\u4e91\u8272</div>\n    <div class=\"code\">GL</div>\n  </div>\n</div>\n<div class=\"card\" onclick=\"launch(\'mv\')\">\n  <div class=\"icon-block\" style=\"background:linear-gradient(135deg,#6c5ce7,#3d3d6b)\">\n    <span class=\"symbol\">\u25b6</span>\n  </div>\n  <div class=\"info\">\n    <div class=\"name\">\u4e91\u5f71</div>\n    <div class=\"code\">MV</div>\n  </div>\n</div>\n<div class=\"card\" onclick=\"launch(\'yy\')\">\n  <div class=\"icon-block\" style=\"background:linear-gradient(135deg,#e17055,#f9a825)\">\n    <span class=\"symbol\">\ud83c\udfa7</span>\n  </div>\n  <div class=\"info\">\n    <div class=\"name\">\u4e91\u97f3</div>\n    <div class=\"code\">YY</div>\n  </div>\n</div>\n<div class=\"card\" onclick=\"launch(\'pz\')\">\n  <div class=\"icon-block\" style=\"background:linear-gradient(135deg,#00b894,#006266)\">\n    <span class=\"symbol\">\ud83d\udcf7</span>\n  </div>\n  <div class=\"info\">\n    <div class=\"name\">\u4e91\u518c</div>\n    <div class=\"code\">PZ</div>\n  </div>\n</div>\n<div class=\"card\" onclick=\"launch(\'qy\')\">\n  <div class=\"icon-block\" style=\"background:linear-gradient(135deg,#f9a825,#c49000)\">\n    <span class=\"symbol\">\ud83e\udeb7</span>\n  </div>\n  <div class=\"info\">\n    <div class=\"name\">\u4e91\u542c</div>\n    <div class=\"code\">QY</div>\n  </div>\n</div>\n\n</div>\n<script>\nvar _host = \"tunnel.sethshi.xyz\";\nvar _lan = \"\";\nvar _lanReady = false;\n\n// LAN probe\n(function(){\n  try {\n    var x = new XMLHttpRequest();\n    x.open(\"HEAD\", \"http://192.168.0.10:8082/\", true);\n    x.timeout = 2000;\n    x.onload = function() { _lan = \"192.168.0.10\"; _lanReady = true; };\n    x.onerror = function() { _lanReady = true; };\n    x.ontimeout = function() { _lanReady = true; };\n    x.send();\n  } catch(e) { _lanReady = true; }\n})();\n\nfunction launch(code) {\n  var apps = {\n    \"gl\":{port:8081,path:\"/\"},\"mv\":{port:8082,path:\"/\"},\"yy\":{port:8083,path:\"/\"},\"pz\":{port:8084,path:\"/\"},\"qy\":{port:8085,path:\"/\"}\n  };\n  var app = apps[code];\n  if (!app) return;\n  // Priority: LAN > WAN (Java DoH resolves domain to direct IPv6)\n  if (_lan) {\n    window.location.href = \"launch://\" + _lan + \":\" + app.port + app.path;\n    return;\n  }\n  if (_lanReady) {\n    window.location.href = \"launch://\" + _host + \":\" + app.port + app.path;\n    return;\n  }\n  // LAN probe not done yet, wait briefly\n  setTimeout(function() { launch(code); }, 200);\n}\n\n</script>\n</body></html>\n"

    return-object v0
.end method

.method public onBackPressed()V
    .locals 8

    .line 69
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->customView:Landroid/view/View;

    if-eqz v0, :cond_1

    .line 70
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->customViewCallback:Landroid/webkit/WebChromeClient$CustomViewCallback;

    if-eqz v0, :cond_0

    invoke-interface {v0}, Landroid/webkit/WebChromeClient$CustomViewCallback;->onCustomViewHidden()V

    .line 71
    :cond_0
    return-void

    .line 73
    :cond_1
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    if-eqz v0, :cond_a

    .line 74
    invoke-virtual {v0}, Landroid/webkit/WebView;->getUrl()Ljava/lang/String;

    move-result-object v0

    .line 75
    const/4 v1, 0x0

    const/4 v2, 0x1

    if-eqz v0, :cond_3

    const-string v3, "data:"

    invoke-virtual {v0, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    if-nez v3, :cond_3

    const-string v3, "http://localhost"

    invoke-virtual {v0, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    if-eqz v3, :cond_2

    goto :goto_0

    :cond_2
    const/4 v3, 0x0

    goto :goto_1

    :cond_3
    :goto_0
    const/4 v3, 0x1

    .line 77
    :goto_1
    if-nez v3, :cond_8

    iget-boolean v3, p0, Lcom/seth/shangwei/MainActivity;->_onLauncher:Z

    if-eqz v3, :cond_4

    goto :goto_3

    .line 86
    :cond_4
    iput-boolean v1, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    .line 88
    move-object v7, v0

    const-string v1, "192.168.0.10"

    invoke-virtual {v7, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v3

    if-nez v3, :cond_6

    const-string v3, "tunnel.sethshi.xyz"

    invoke-virtual {v7, v3}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v4

    if-nez v4, :cond_6

    const-string v1, "240e:30d"

    invoke-virtual {v7, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-nez v1, :cond_6

    const-string v1, "tunnel.sethshi.xyz"

    invoke-virtual {v7, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :cond_5

    goto :goto_2

    .line 94
    :cond_5
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    invoke-virtual {v0}, Landroid/webkit/WebView;->canGoBack()Z

    move-result v0

    if-eqz v0, :cond_a

    .line 95
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    invoke-virtual {v0}, Landroid/webkit/WebView;->goBack()V

    .line 96
    return-void

    .line 89
    :cond_6
    :goto_2
    const/4 v1, 0x1

    iput-boolean v1, p0, Lcom/seth/shangwei/MainActivity;->_onLauncher:Z

    .line 90
    iget-boolean v3, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    if-eqz v3, :cond_7

    iput-boolean v1, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    .line 91
    return-void

    :cond_7
    invoke-super {p0}, Landroid/app/Activity;->onBackPressed()V

    return-void

    .line 78
    :cond_8
    :goto_3
    iget-boolean v0, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    if-eqz v0, :cond_9

    .line 79
    invoke-super {p0}, Landroid/app/Activity;->onBackPressed()V

    .line 80
    return-void

    .line 82
    :cond_9
    iput-boolean v2, p0, Lcom/seth/shangwei/MainActivity;->_backOnce:Z

    .line 84
    return-void

    .line 99
    :cond_a
    invoke-super {p0}, Landroid/app/Activity;->onBackPressed()V

    .line 100
    return-void
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .locals 7

    .line 34
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    const/4 v0, 0x1

    invoke-static {v0}, Landroid/webkit/WebView;->setWebContentsDebuggingEnabled(Z)V

    .line 36
    invoke-virtual {p0}, Lcom/seth/shangwei/MainActivity;->getWindow()Landroid/view/Window;

    move-result-object p1

    const/16 v0, 0x400

    invoke-virtual {p1, v0, v0}, Landroid/view/Window;->setFlags(II)V

    .line 41
    new-instance p1, Landroid/widget/FrameLayout;

    invoke-direct {p1, p0}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    iput-object p1, p0, Lcom/seth/shangwei/MainActivity;->root:Landroid/widget/FrameLayout;

    .line 42
    invoke-virtual {p0, p1}, Lcom/seth/shangwei/MainActivity;->setContentView(Landroid/view/View;)V

    .line 44
    new-instance p1, Landroid/webkit/WebView;

    invoke-direct {p1, p0}, Landroid/webkit/WebView;-><init>(Landroid/content/Context;)V

    iput-object p1, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    .line 45
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->root:Landroid/widget/FrameLayout;

    new-instance v1, Landroid/view/ViewGroup$LayoutParams;

    const/4 v2, -0x1

    invoke-direct {v1, v2, v2}, Landroid/view/ViewGroup$LayoutParams;-><init>(II)V

    invoke-virtual {v0, p1, v1}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 50
    iget-object p1, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    invoke-virtual {p1}, Landroid/webkit/WebView;->getSettings()Landroid/webkit/WebSettings;

    move-result-object p1

    .line 51
    const/4 v0, 0x1

    invoke-virtual {p1, v0}, Landroid/webkit/WebSettings;->setJavaScriptEnabled(Z)V

    .line 52
    invoke-virtual {p1, v0}, Landroid/webkit/WebSettings;->setDomStorageEnabled(Z)V

    .line 53
    const/4 v1, 0x0

    invoke-virtual {p1, v1}, Landroid/webkit/WebSettings;->setMediaPlaybackRequiresUserGesture(Z)V

    .line 54
    invoke-virtual {p1, v0}, Landroid/webkit/WebSettings;->setAllowFileAccess(Z)V

    .line 55
    invoke-virtual {p1, v1}, Landroid/webkit/WebSettings;->setBuiltInZoomControls(Z)V

    .line 56
    invoke-virtual {p1, v1}, Landroid/webkit/WebSettings;->setSupportZoom(Z)V

    .line 57
    invoke-virtual {p1, v0}, Landroid/webkit/WebSettings;->setUseWideViewPort(Z)V

    .line 58
    invoke-virtual {p1, v0}, Landroid/webkit/WebSettings;->setLoadWithOverviewMode(Z)V

    .line 60
    iget-object p1, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    new-instance v0, Lcom/seth/shangwei/SVWVC;

    invoke-direct {v0}, Lcom/seth/shangwei/SVWVC;-><init>()V

    invoke-virtual {p1, v0}, Landroid/webkit/WebView;->setWebViewClient(Landroid/webkit/WebViewClient;)V

    .line 61
    iget-object p1, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    new-instance v0, Lcom/seth/shangwei/SVWCC;

    invoke-direct {v0, p0}, Lcom/seth/shangwei/SVWCC;-><init>(Lcom/seth/shangwei/MainActivity;)V

    invoke-virtual {p1, v0}, Landroid/webkit/WebView;->setWebChromeClient(Landroid/webkit/WebChromeClient;)V

    .line 63
    invoke-virtual {p0}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v0

    invoke-static {v0}, Lcom/seth/shangwei/SVWVC;->_setAppContext(Landroid/content/Context;)V

    # Smart start URL via async 3-probe routing
    # 1. Show blank splash screen (non-blocking)
    const-string v0, "<html><body style=\"background:#0a0a0f;margin:0;padding:0\"></body></html>"
    const-string v1, "text/html"
    const-string v2, "UTF-8"
    invoke-virtual {p1, v0, v1, v2}, Landroid/webkit/WebView;->loadData(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V

    # 2. Start background probe thread
    new-instance v0, Lcom/seth/shangwei/ProbeThread;
    invoke-direct {v0, p0}, Lcom/seth/shangwei/ProbeThread;-><init>(Lcom/seth/shangwei/MainActivity;)V
    invoke-virtual {v0}, Lcom/seth/shangwei/ProbeThread;->start()V

    .line 65
    return-void
.end method

.method protected onDestroy()V
    .locals 2

    .line 116
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    if-eqz v0, :cond_0

    .line 117
    iget-object v1, p0, Lcom/seth/shangwei/MainActivity;->root:Landroid/widget/FrameLayout;

    invoke-virtual {v1, v0}, Landroid/widget/FrameLayout;->removeView(Landroid/view/View;)V

    .line 118
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    invoke-virtual {v0}, Landroid/webkit/WebView;->destroy()V

    .line 120
    :cond_0
    invoke-super {p0}, Landroid/app/Activity;->onDestroy()V

    .line 121
    return-void
.end method

.method protected onPause()V
    .locals 1

    .line 110
    invoke-super {p0}, Landroid/app/Activity;->onPause()V

    .line 111
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    if-eqz v0, :cond_0

    invoke-virtual {v0}, Landroid/webkit/WebView;->pauseTimers()V

    .line 112
    :cond_0
    return-void
.end method

.method protected onResume()V
    .locals 1

    .line 104
    invoke-super {p0}, Landroid/app/Activity;->onResume()V

    .line 105
    iget-object v0, p0, Lcom/seth/shangwei/MainActivity;->webView:Landroid/webkit/WebView;

    if-eqz v0, :cond_0

    invoke-virtual {v0}, Landroid/webkit/WebView;->resumeTimers()V

    .line 106
    :cond_0
    return-void
.end method

.method setCV(Landroid/view/View;)V
    .locals 0

    .line 123
    iput-object p1, p0, Lcom/seth/shangwei/MainActivity;->customView:Landroid/view/View;

    return-void
.end method

.method setCVCB(Landroid/webkit/WebChromeClient$CustomViewCallback;)V
    .locals 0

    .line 125
    iput-object p1, p0, Lcom/seth/shangwei/MainActivity;->customViewCallback:Landroid/webkit/WebChromeClient$CustomViewCallback;

    return-void
.end method

.method setLastLaunch(Ljava/lang/String;)V
    .locals 0

    .line 131
    iput-object p1, p0, Lcom/seth/shangwei/MainActivity;->_lastLaunch:Ljava/lang/String;

    return-void
.end method
