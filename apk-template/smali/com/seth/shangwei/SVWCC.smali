.class public Lcom/seth/shangwei/SVWCC;
.super Landroid/webkit/WebChromeClient;
.source "SVWCC.java"


# instance fields
.field private act:Lcom/seth/shangwei/MainActivity;


# direct methods
.method public constructor <init>(Lcom/seth/shangwei/MainActivity;)V
    .locals 0

    .line 13
    invoke-direct {p0}, Landroid/webkit/WebChromeClient;-><init>()V

    iput-object p1, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    return-void
.end method


# virtual methods
.method public onHideCustomView()V
    .locals 4

    .line 33
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getCV()Landroid/view/View;

    move-result-object v0

    if-nez v0, :cond_0

    return-void

    .line 34
    :cond_0
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getRoot()Landroid/widget/FrameLayout;

    move-result-object v0

    iget-object v1, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v1}, Lcom/seth/shangwei/MainActivity;->getCV()Landroid/view/View;

    move-result-object v1

    invoke-virtual {v0, v1}, Landroid/widget/FrameLayout;->removeView(Landroid/view/View;)V

    .line 35
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getRoot()Landroid/widget/FrameLayout;

    move-result-object v0

    iget-object v1, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v1}, Lcom/seth/shangwei/MainActivity;->getWV()Landroid/webkit/WebView;

    move-result-object v1

    new-instance v2, Landroid/view/ViewGroup$LayoutParams;

    const/4 v3, -0x1

    invoke-direct {v2, v3, v3}, Landroid/view/ViewGroup$LayoutParams;-><init>(II)V

    invoke-virtual {v0, v1, v2}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 39
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    const/4 v1, 0x0

    invoke-virtual {v0, v1}, Lcom/seth/shangwei/MainActivity;->setCV(Landroid/view/View;)V

    .line 40
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0, v1}, Lcom/seth/shangwei/MainActivity;->setCVCB(Landroid/webkit/WebChromeClient$CustomViewCallback;)V

    .line 41
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Lcom/seth/shangwei/MainActivity;->setRequestedOrientation(I)V

    .line 42
    return-void
.end method

.method public onShowCustomView(Landroid/view/View;Landroid/webkit/WebChromeClient$CustomViewCallback;)V
    .locals 2

    .line 17
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getCV()Landroid/view/View;

    move-result-object v0

    if-eqz v0, :cond_0

    .line 18
    invoke-interface {p2}, Landroid/webkit/WebChromeClient$CustomViewCallback;->onCustomViewHidden()V

    .line 19
    return-void

    .line 21
    :cond_0
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0, p1}, Lcom/seth/shangwei/MainActivity;->setCV(Landroid/view/View;)V

    .line 22
    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0, p2}, Lcom/seth/shangwei/MainActivity;->setCVCB(Landroid/webkit/WebChromeClient$CustomViewCallback;)V

    .line 23
    iget-object p2, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {p2}, Lcom/seth/shangwei/MainActivity;->getRoot()Landroid/widget/FrameLayout;

    move-result-object p2

    iget-object v0, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getWV()Landroid/webkit/WebView;

    move-result-object v0

    invoke-virtual {p2, v0}, Landroid/widget/FrameLayout;->removeView(Landroid/view/View;)V

    .line 24
    iget-object p2, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {p2}, Lcom/seth/shangwei/MainActivity;->getRoot()Landroid/widget/FrameLayout;

    move-result-object p2

    new-instance v0, Landroid/view/ViewGroup$LayoutParams;

    const/4 v1, -0x1

    invoke-direct {v0, v1, v1}, Landroid/view/ViewGroup$LayoutParams;-><init>(II)V

    invoke-virtual {p2, p1, v0}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 28
    iget-object p1, p0, Lcom/seth/shangwei/SVWCC;->act:Lcom/seth/shangwei/MainActivity;

    const/4 p2, 0x0

    invoke-virtual {p1, p2}, Lcom/seth/shangwei/MainActivity;->setRequestedOrientation(I)V

    .line 29
    return-void
.end method
