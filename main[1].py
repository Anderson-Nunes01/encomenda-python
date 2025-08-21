import json
import os
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import platform

if platform == 'android':
    from android.storage import app_storage_path
    from os.path import join
    app_path = app_storage_path()
    dados = join(app_path, "dados_cliente.json")
else:
    dados = "dados_cliente.json"


clientes = []


class MainScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(10)
        self.spacing = dp(10)
        
        # Título
        self.add_widget(Label(text="NUNES ENCOMENDAS", size_hint=(1, 0.1), font_size='24sp', bold=True,color=(0,1,0,1)))
        
        # Botões principais
        button_grid = GridLayout(cols=2, spacing=dp(10), size_hint=(1, 0.6))
        
        buttons = [
            ("Adicionar Cliente", self.show_add_client),
            ("Fazer Encomenda", self.show_add_order),
            ("Ver Clientes", self.show_clients),
            ("Ver Encomendas", self.show_client_orders),
            ("Levantar Encomenda", self.mark_as_picked_up),
            ("Liquidar Encomenda", self.mark_as_paid),
            ("Relatório Geral", self.show_report),
            ("Salvar e sair", self.save_and_exit)
        ]
        
        for text, callback in buttons:
            btn = Button(text=text, size_hint_y=None, height=dp(60),background_color=(0,0,1,1))
            btn.bind(on_press=callback)
            button_grid.add_widget(btn)
        
        self.add_widget(button_grid)
        
        # Status bar
        self.status_label = Label(text="Pronto", size_hint=(1, 0.05))
        self.add_widget(self.status_label)
        
        # Carrega os dados
        self.carregar_dados()
    
    def carregar_dados(self):
        global clientes
        if os.path.exists(dados):
            try:
                with open(dados, "r", encoding="utf-8") as f:
                    clientes = json.load(f)
                    self.status_label.text = "Dados carregados com sucesso!"
            except Exception as e:
                self.status_label.text = f"Erro ao carregar dados: {e}"
        else:
            self.status_label.text = "Nenhum dado salvo. Iniciando lista vazia."
    
    def salvar_dados(self):
        try:
            with open(dados, "w", encoding="utf-8") as f:
                json.dump(clientes, f, indent=4, ensure_ascii=False)
                self.status_label.text = "Dados salvos com sucesso!"
                return True
        except Exception as e:
            self.status_label.text = f"Erro ao salvar dados: {e}"
            return False
    
    def show_add_client(self, instance):
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(20))
        
        name_input = TextInput(hint_text="Nome do cliente", size_hint_y=None, height=dp(40))
        phone_input = TextInput(hint_text="Número de celular", size_hint_y=None, height=dp(40))
        
        content.add_widget(name_input)
        content.add_widget(phone_input)
        
        btn_submit = Button(text="Adicionar", size_hint_y=None, height=dp(50))
        btn_submit.background_color=(0.1,0.2,0.3,1)
        btn_cancel = Button(text="Cancelar", size_hint_y=None, height=dp(50))
        btn_cancel.background_color=(0.1,0.2,0.3,1)
        
        btn_layout = BoxLayout(spacing=dp(10))
        btn_layout.add_widget(btn_submit)
        btn_layout.add_widget(btn_cancel)
        content.add_widget(btn_layout)
        
        popup = Popup(title="Adicionar Cliente", content=content, size_hint=(0.8, 0.5))
        
        def submit(instance):
            nome = name_input.text.strip()
            numero = phone_input.text.strip()
            
            if nome and numero:
                try:
                    numero = int(numero)
                    cliente = {
                        "nome": nome,
                        "numero": numero,
                        "encomendas": []
                    }
                    clientes.append(cliente)
                    self.status_label.text = "Cliente adicionado com sucesso!"
                    popup.dismiss()
                except ValueError:
                    self.status_label.text = "Número inválido! Use apenas dígitos."
            else:
                self.status_label.text = "Preencha todos os campos!"
        
        btn_submit.bind(on_press=submit)
        btn_cancel.bind(on_press=popup.dismiss)
        
        popup.open()
    
    def show_add_order(self, instance):
        if not clientes:
            self.status_label.text = "Nenhum cliente cadastrado. Adicione um cliente primeiro."
            return
        
        # Layout principal com ScrollView
        main_layout = BoxLayout(orientation='vertical')
        
        # ScrollView para os campos
        scroll = ScrollView(do_scroll_x=False)
        content = GridLayout(cols=1, spacing=dp(10), padding=dp(20), size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        # Selecionar cliente
        client_names = [cli["nome"] for cli in clientes]
        client_spinner = Spinner(text="Selecione o cliente", values=client_names, size_hint_y=None, height=dp(40))
        
        content.add_widget(Label(text="Cliente:", size_hint_y=None, height=dp(30)))
        content.add_widget(client_spinner)
        
        # Campos da encomenda
        fields = [
            ("Artigo:", TextInput(hint_text="Artigo", size_hint_y=None, height=dp(40))),
            ("Preço de compra (MT):", TextInput(hint_text="Preço de compra", size_hint_y=None, height=dp(40))),
            ("Preço de venda (MT):", TextInput(hint_text="Preço de venda", size_hint_y=None, height=dp(40))),
            ("Valor pago (MT):", TextInput(hint_text="Valor pago", size_hint_y=None, height=dp(40))),
            ("Descrição:", TextInput(hint_text="Tamanho, cor, etc.", size_hint_y=None, height=dp(60))),
            ("Quantidade:", TextInput(hint_text="Quantidade", size_hint_y=None, height=dp(40))),
            ("Prazo (dd/mm/aaaa):", TextInput(hint_text="Prazo de entrega", size_hint_y=None, height=dp(40)))
        ]
        
        for label_text, field in fields:
            content.add_widget(Label(text=label_text, size_hint_y=None, height=dp(30)))
            content.add_widget(field)
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        # Botões (fixos na parte inferior)
        btn_submit = Button(text="Adicionar Encomenda", size_hint_y=None, height=dp(50))
        btn_cancel = Button(text="Cancelar", size_hint_y=None, height=dp(50))
        
        btn_layout = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        btn_layout.add_widget(btn_submit)
        btn_layout.add_widget(btn_cancel)
        main_layout.add_widget(btn_layout)
        
        popup = Popup(title="Nova Encomenda", content=main_layout, size_hint=(0.9, 0.9))
        
        def submit(instance):
            try:
                cliente_idx = client_names.index(client_spinner.text)
                cliente = clientes[cliente_idx]
                
                # Obter valores dos campos
                artigo = fields[0][1].text.strip()
                compra = float(fields[1][1].text)
                venda = float(fields[2][1].text)
                pago = float(fields[3][1].text)
                descri = fields[4][1].text.strip()
                quantidade = int(fields[5][1].text)
                prazo = fields[6][1].text.strip()
                
                total = venda * quantidade
                divida = total - pago
                lucro = (venda - compra) * quantidade
                ata = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                
                cliente["encomendas"].append({
                    'ARTIGO': artigo,
                    'Descricao': descri,
                    'PRECO': venda,
                    'Quantidade': quantidade,
                    'VALOR PAGO': pago,
                    'VALOR EM DIVIDA': divida,
                    'LUCRO ': lucro,
                    'data': ata,
                    'PREVISAO DE CHEGADA': prazo,
                    'LEVANTADA': False,
                    'LIQUIDADA': False
                })
                
                self.status_label.text = "Encomenda adicionada com sucesso!"
                popup.dismiss()
            except ValueError:
                self.status_label.text = "Valores inválidos! Verifique os dados."
            except Exception as e:
                self.status_label.text = f"Erro: {e}"
        
        btn_submit.bind(on_press=submit)
        btn_cancel.bind(on_press=popup.dismiss)
        
        popup.open()
    
    def show_clients(self, instance):
        if not clientes:
            self.status_label.text = "Nenhum cliente cadastrado."
            return
        
        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        for i, cliente in enumerate(clientes):
            btn = Button(text=f"{i+1}. {cliente['nome']} - {cliente['numero']}", 
                         size_hint_y=None, height=dp(50))
            btn.bind(on_press=lambda btn, idx=i: self.show_client_details(idx))
            grid.add_widget(btn)
        
        scroll.add_widget(grid)
        
        popup = Popup(title="Lista de Clientes", content=scroll, size_hint=(0.8, 0.8))
        popup.open()
    
    def show_client_details(self, idx):
        cliente = clientes[idx]
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Parte superior (informações fixas)
        info_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100))
        info = f"Nome: {cliente['nome']}\nNúmero: {cliente['numero']}\n"
        info += f"Total de encomendas: {len(cliente['encomendas'])}"
        info_layout.add_widget(Label(text=info))
        
        main_layout.add_widget(info_layout)
        
        # Parte rolável (encomendas)
        if cliente['encomendas']:
            scroll = ScrollView()
            grid = GridLayout(cols=1, spacing=dp(5), size_hint_y=None)
            grid.bind(minimum_height=grid.setter('height'))
            
            for i, enco in enumerate(cliente['encomendas']):
                status = "Levantada" if enco['LEVANTADA'] else "Não levantada"
                status += " | Liquidada" if enco['LIQUIDADA'] else " | Não liquidada"
                
                btn = Button(text=f"{i+1}. {enco['ARTIGO']} - {status}", 
                             size_hint_y=None, height=dp(50))
                btn.bind(on_press=lambda btn, idx_cli=idx, idx_enc=i: 
                         self.show_order_details(idx_cli, idx_enc))
                grid.add_widget(btn)
            
            scroll.add_widget(grid)
            main_layout.add_widget(scroll)
        
        # Botões inferiores
        btn_layout = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        btn_remove = Button(text="Remover Cliente")
        btn_remove.background_color=(0.1,0.2,0.3,1)
        btn_close = Button(text="Fechar")
        btn_close.background_color=(0.1,0.2,0.3,1)

        
        btn_layout.add_widget(btn_remove)
        btn_layout.add_widget(btn_close)
        main_layout.add_widget(btn_layout)
        
        popup = Popup(title="Detalhes do Cliente", content=main_layout, size_hint=(0.8, 0.8))
        
        def remove_client(instance):
            clientes.pop(idx)
            self.status_label.text = f"Cliente {cliente['nome']} removido com sucesso!"
            popup.dismiss()
        
        btn_remove.bind(on_press=remove_client)
        btn_close.bind(on_press=popup.dismiss)
        
        popup.open()
        
    def show_client_orders(self, instance):
        self.show_clients(instance)  
    
    def show_order_details(self, client_idx, order_idx):
        cliente = clientes[client_idx]
        enco = cliente['encomendas'][order_idx]
        
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(20))
        
        info = f"Artigo: {enco['ARTIGO']}\n"
        info += f"Descrição: {enco['Descricao']}\n"
        info += f"Preço: {enco['PRECO']} MT\n"
        info += f"Quantidade: {enco['Quantidade']}\n"
        info += f"Valor pago: {enco['VALOR PAGO']} MT\n"
        info += f"Valor em dívida: {enco['VALOR EM DIVIDA']} MT\n"
        info += f"Lucro: {enco['LUCRO ']} MT\n"
        info += f"Data: {enco['data']}\n"
        info += f"Previsão de chegada: {enco['PREVISAO DE CHEGADA']}\n"
        info += f"Levantada: {'SIM' if enco['LEVANTADA'] else 'NÃO'}\n"
        info += f"Liquidada: {'SIM' if enco['LIQUIDADA'] else 'NÃO'}"
        
        content.add_widget(Label(text=info, size_hint_y=None, height=dp(300)))
        
        btn_remove = Button(text="Remover Encomenda", size_hint_y=None, height=dp(50))
        btn_close = Button(text="Fechar", size_hint_y=None, height=dp(50))
        
        btn_layout = BoxLayout(spacing=dp(10))
        btn_layout.add_widget(btn_remove)
        btn_layout.add_widget(btn_close)
        content.add_widget(btn_layout)
        
        popup = Popup(title="Detalhes da Encomenda", content=content, size_hint=(0.8, 0.8))
        
        def remove_order(instance):
            cliente['encomendas'].pop(order_idx)
            self.status_label.text = "Encomenda removida com sucesso!"
            popup.dismiss()
        
        btn_remove.bind(on_press=remove_order)
        btn_close.bind(on_press=popup.dismiss)
        
        popup.open()
    
    def mark_as_picked_up(self, instance):
        if not clientes:
            self.status_label.text = "Nenhum cliente cadastrado."
            return
        
        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        for i, cliente in enumerate(clientes):
            if cliente['encomendas']:
                for j, enco in enumerate(cliente['encomendas']):
                    if not enco['LEVANTADA']:
                        btn = Button(text=f"{cliente['nome']}: {enco['ARTIGO']}", 
                                     size_hint_y=None, height=dp(50))
                        btn.bind(on_press=lambda btn, idx_cli=i, idx_enc=j: 
                                 self.toggle_picked_up(idx_cli, idx_enc, True))
                        grid.add_widget(btn)
        
        if len(grid.children) == 0:
            content = Label(text="Nenhuma encomenda pendente para levantar")
            scroll.add_widget(content)
        else:
            scroll.add_widget(grid)
        
        popup = Popup(title="Marcar como Levantada", content=scroll, size_hint=(0.8, 0.8))
        popup.open()
    
    def mark_as_paid(self, instance):
        if not clientes:
            self.status_label.text = "Nenhum cliente cadastrado."
            return
        
        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        for i, cliente in enumerate(clientes):
            if cliente['encomendas']:
                for j, enco in enumerate(cliente['encomendas']):
                    if not enco['LIQUIDADA']:
                        btn = Button(text=f"{cliente['nome']}: {enco['ARTIGO']}", 
                                     size_hint_y=None, height=dp(50))
                        btn.bind(on_press=lambda btn, idx_cli=i, idx_enc=j: 
                                 self.toggle_paid(idx_cli, idx_enc, True))
                        grid.add_widget(btn)
        
        if len(grid.children) == 0:
            content = Label(text="Nenhuma encomenda pendente para liquidar")
            scroll.add_widget(content)
        else:
            scroll.add_widget(grid)
        
        popup = Popup(title="Marcar como Liquidada", content=scroll, size_hint=(0.8, 0.8))
        popup.open()
    
    def toggle_picked_up(self, client_idx, order_idx, value):
        clientes[client_idx]['encomendas'][order_idx]['LEVANTADA'] = value
        self.status_label.text = "Encomenda marcada como levantada!"
    
    def toggle_paid(self, client_idx, order_idx, value):
        clientes[client_idx]['encomendas'][order_idx]['LIQUIDADA'] = value
        self.status_label.text = "Encomenda marcada como liquidada!"
    
    def show_report(self, instance):
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(20))
        
        total_clientes = len(clientes)
        total_encomendas = sum(len(cliente["encomendas"]) for cliente in clientes)
        
        try:
            lucro_total = sum(enco['LUCRO '] for cliente in clientes for enco in cliente['encomendas'])
        except:
            lucro_total = 0
        
        info = f"TOTAL DE CLIENTES: {total_clientes}\n"
        info += f"ENCOMENDAS TOTAIS: {total_encomendas}\n"
        info += f"LUCRO TOTAL: {lucro_total} MT\n"
        
        content.add_widget(Label(text=info, size_hint_y=None, height=dp(150)))
        
        btn_close = Button(text="Fechar", size_hint_y=None, height=dp(50))
        content.add_widget(btn_close)
        
        popup = Popup(title="Relatório Geral", content=content, size_hint=(0.8, 0.5))
        btn_close.bind(on_press=popup.dismiss)
        popup.open()
    
    def save_and_exit(self, instance):
        if self.salvar_dados():
            App.get_running_app().stop()

class NunesEncomendasApp(App):
    def build(self):
        Window.clearcolor = (0.6, 0.3, 0.8, 1)
        return MainScreen()

if __name__ == '__main__':
    NunesEncomendasApp().run()