.class public Landroid/webkit/WebView;
.super Landroid/view/View;
.source "WebView.java"


# direct methods
.method public constructor <init>(Landroid/content/Context;)V
    .locals 0

    .line 3
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    return-void
.end method


# virtual methods
.method public canGoBack()Z
    .locals 1

    .line 10
    const/4 v0, 0x0

    return v0
.end method

.method public destroy()V
    .locals 0

    .line 14
    return-void
.end method

.method public evaluateJavascript(Ljava/lang/String;Landroid/webkit/ValueCallback;)V
    .locals 0
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "(",
            "Ljava/lang/String;",
            "Landroid/webkit/ValueCallback<",
            "Ljava/lang/String;",
            ">;)V"
        }
    .end annotation

    .line 15
    return-void
.end method

.method public getSettings()Landroid/webkit/WebSettings;
    .locals 1

    .line 8
    const/4 v0, 0x0

    return-object v0
.end method

.method public getUrl()Ljava/lang/String;
    .locals 1

    .line 11
    const/4 v0, 0x0

    return-object v0
.end method

.method public goBack()V
    .locals 0

    .line 9
    return-void
.end method

.method public loadDataWithBaseURL(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    .locals 0

    .line 5
    return-void
.end method

.method public loadUrl(Ljava/lang/String;)V
    .locals 0

    .line 4
    return-void
.end method

.method public pauseTimers()V
    .locals 0

    .line 13
    return-void
.end method

.method public resumeTimers()V
    .locals 0

    .line 12
    return-void
.end method

.method public setWebChromeClient(Landroid/webkit/WebChromeClient;)V
    .locals 0

    .line 7
    return-void
.end method

.method public setWebViewClient(Landroid/webkit/WebViewClient;)V
    .locals 0

    .line 6
    return-void
.end method
