"""Mi cuenta: identidad de la sesión y enlaces de instalación de la app."""
from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import ttk
from typing import Any

from ...constants import APP_NAME
from ...oauth import BOT_PERMISSIONS, user_install_url
from ..theme import C
from ..widgets import Avatar, Card, PageHeader, copy_to_clipboard
from .base import Page


class AccountPage(Page):
    key = "account"
    label = "Mi cuenta"
    glyph = "◎"

    def build(self) -> None:
        app = self.app
        self.header = PageHeader(self, app, "Mi cuenta",
                                 "Tu sesión, la aplicación y sus instalaciones.")
        self.header.pack(fill="x", padx=28, pady=(22, 0))
        self.header.button("Actualizar", self.refresh)
        self.body = tk.Frame(self, bg=C.CONTENT)
        self.body.pack(fill="both", expand=True, padx=28, pady=(14, 24))
        self.refresh()

    def refresh(self) -> None:
        for child in self.body.winfo_children():
            child.destroy()
        app = self.app
        account = Card(self.body, padding=16)
        account.pack(fill="x", pady=(0, 12))
        head = tk.Frame(account.body, bg=C.CARD)
        head.pack(fill="x")
        avatar = Avatar(head, app.user.display_name if app.user else "?",
                        64, bg=C.CARD, theme=app.theme)
        avatar.pack(side="left")
        if app.user is not None:
            app.images.apply(avatar, app.user.avatar_url, 64)
        info = tk.Frame(head, bg=C.CARD)
        info.pack(side="left", padx=(14, 0), fill="x", expand=True)
        tk.Label(info, text=app.user.display_name if app.user else "Sin cuenta",
                 bg=C.CARD, fg=C.TEXT, font=app.theme.font(15, "bold"),
                 anchor="w").pack(fill="x")
        if app.user is not None:
            tk.Label(info, text=f"{app.user.tag}  ·  ID {app.user.id}",
                     bg=C.CARD, fg=C.MUTED,
                     font=(app.theme.mono_family, 9), anchor="w").pack(fill="x")
        kind = {"oauth": "Cuenta (OAuth2)", "bot": "Aplicación (bot)",
                "demo": "Demostración", "user": "Cuenta de usuario"}.get(
            app.session_kind, str(app.session_kind))
        tk.Label(info, text=f"Sesión: {kind}  ·  {APP_NAME}",
                 bg=C.CARD, fg=C.FAINT, font=app.theme.font(8),
                 anchor="w").pack(fill="x", pady=(4, 0))

        app_card = Card(self.body, padding=16)
        app_card.pack(fill="x", pady=(0, 12))
        tk.Label(app_card.body, text="APLICACIÓN", bg=C.CARD, fg=C.MUTED,
                 font=app.theme.font(8, "bold"), anchor="w").pack(fill="x")
        tk.Label(app_card.body, text=f"Client ID: {app.client_id}",
                 bg=C.CARD, fg=C.TEXT, font=(app.theme.mono_family, 9),
                 anchor="w").pack(fill="x", pady=(4, 2))
        tk.Label(app_card.body,
                 text="La instalación en cuenta (user install) permite usar los comandos "
                      "de la aplicación desde tu cuenta. No da acceso a tus mensajes "
                      "privados, amigos, bloqueos ni historial personal.",
                 bg=C.CARD, fg=C.FAINT, font=app.theme.font(8), anchor="w",
                 justify="left", wraplength=820).pack(fill="x", pady=(0, 10))
        row = tk.Frame(app_card.body, bg=C.CARD)
        row.pack(fill="x")
        self._link_button(row, "Instalar en mi cuenta",
                          user_install_url(app.client_id), "SmallAccent.TButton")
        server_url = (
            f"https://discord.com/oauth2/authorize?client_id={app.client_id}"
            f"&permissions={BOT_PERMISSIONS}&scope=bot%20applications.commands")
        self._link_button(row, "Añadir bot a un servidor", server_url,
                          "Small.TButton", padx=(8, 0))

        note = Card(self.body, padding=14)
        note.pack(fill="x")
        tk.Label(note.body, text="QUÉ NO HACE ESTA SECCIÓN",
                 bg=C.CARD, fg=C.MUTED, font=app.theme.font(8, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(note.body,
                 text="No lee tus mensajes directos ni el historial de tu cuenta, "
                      "no gestiona amigos, solicitudes, bloqueados ni silenciados. "
                      "Esas funciones no están disponibles para bots y automatizarlas "
                      "con una cuenta sería self-bot, prohibido por Discord.",
                 bg=C.CARD, fg=C.FAINT, font=app.theme.font(8), anchor="w",
                 justify="left", wraplength=820).pack(fill="x", pady=(4, 0))

    def _link_button(self, parent: tk.Misc, text: str, url: str,
                     style: str, padx: tuple[int, int] = (0, 0)) -> None:
        button = ttk.Button(parent, text=text, style=style,
                            command=lambda: webbrowser.open(url))
        button.pack(side="left", padx=padx)
        ttk.Button(parent, text="Copiar enlace", style="Small.TButton",
                   command=lambda: self._copy(url)).pack(side="left", padx=(8, 0))

    def _copy(self, url: str) -> None:
        copy_to_clipboard(self, url)
        self.app.toasts.show("Enlace copiado.", "success")
