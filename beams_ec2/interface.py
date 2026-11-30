"""Presentation layer; calculation and export data remain untouched."""
import math
import tkinter as tk
from tkinter import ttk
import pandas as pd

LABELS = {
    'member':'Barra', 'name':'Designação', 'story':'Piso', 'case':'Combinação',
    'status':'Estado global', 'section_type':'Tipo de secção',
    'section_geometry_summary':'Secção', 'length_m':'Comprimento (m)',
    'm_pos_ed_kNm':'Momento positivo (kNm)', 'm_neg_ed_kNm':'Momento negativo (kNm)',
    'v_ed_kN':'Esforço transverso (kN)', 't_ed_kNm':'Torção (kNm)',
    'bot_rebar':'Armadura inferior', 'top_rebar':'Armadura superior',
    'skin_rebar':'Armadura de pele', 'solution':'Estribos',
    'service_status':'ELS da secção (sem flecha)', 'service_note':'Diagnóstico ELS',
    'service_pending_checks':'Verificações por concluir', 'service_required_data':'Ação necessária',
    'service_wk_est_mm':'Abertura de fendas (mm)', 'service_deflection_status':'Estado da flecha',
    'service_crack_status':'Estado da fendilhação', 'service_stress_status':'Estado das tensões no aço',
    'service_concrete_status':'Estado das tensões no betão',
    'failure_reason':'Motivo do incumprimento', 'failure_type':'Tipo de incumprimento',
    'detailing_issues':'Aspetos de pormenorização', 'detailing_status':'Estado da pormenorização',
    'eta_m_pos':'Utilização à flexão positiva', 'eta_m_neg':'Utilização à flexão negativa',
}
PRIORITY = ['member','name','story','case','status','section_geometry_summary',
            'bot_rebar','top_rebar','solution','service_status','service_pending_checks']


def label(column):
    return LABELS.get(column, str(column).replace('_',' ').strip().capitalize())


def install(App, sidebar_builder):
    original_show = App.show_df

    def sidebar(self, parent):
        sidebar_builder(self,parent)
        # Keep configuration here; actions and the single status bar live elsewhere.
        for child in parent.winfo_children():
            if isinstance(child,ttk.LabelFrame) and child.cget('text') in (
                '1. Tabela de entrada','5. Cálculo e exportação','6. Estado','7. Notas'):
                child.pack_forget()
            elif isinstance(child,ttk.LabelFrame) and str(child.cget('text')).startswith('BeamsEC2'):
                child.pack_forget()
        self._section_only_els = True
        self._compact_workbook = True
        self.var_history_mode.set('Uma idade efectiva')
        self.var_service_h0.set('0')
        self.var_service_shrinkage.set(True)
        for panel in parent.winfo_children():
            if isinstance(panel,ttk.LabelFrame) and str(panel.cget('text')).startswith('2.'):
                for widget in panel.winfo_children():
                    info=widget.grid_info()
                    if info and int(info['row'])==3:widget.grid_remove()
            if isinstance(panel,ttk.LabelFrame) and panel.cget('text')=='3. Estados-limite de serviço':
                for widget in panel.winfo_children():
                    info=widget.grid_info()
                    if info and int(info['row']) in (3,4,5,6,7,11,13,14):
                        widget.grid_remove()
                ttk.Label(panel,text='Fluência e retração automáticas. h0 calculado pela secção; início de secagem: 7 dias.\nELS da secção: tensões e fendilhação. Flecha não incluída nesta fase.',wraplength=320,style='Subtle.TLabel').grid(row=17,column=0,columnspan=2,sticky='w',pady=6)

    def tabs(self,parent):
        parent.rowconfigure(0,weight=0);parent.rowconfigure(1,weight=1)
        toolbar=ttk.Frame(parent,padding=(8,4,8,10));toolbar.grid(row=0,column=0,sticky='ew')
        actions=ttk.Frame(toolbar);actions.pack(fill='x')
        scope=ttk.Frame(toolbar);scope.pack(fill='x',pady=(6,0))
        ttk.Label(scope,text='Relatório PDF').pack(side='left',padx=(0,8))
        for text,command,style in [('Importar tabela',self.import_file,'TButton'),('Calcular',self.run_design,'Primary.TButton'),('Exportar XLSX',self.export_excel,'TButton'),('Exportar PDF',self.export_pdf_report,'TButton')]:
            ttk.Button(actions,text=text,command=command,style=style).pack(side='left',padx=3)
        ttk.Combobox(scope,textvariable=self.var_pdf_scope,values=['Resumo executivo','Relatório técnico','Memória de cálculo'],state='readonly',width=22).pack(side='left',padx=4)
        ttk.Button(scope,text='Tabela-tipo',command=self.export_template).pack(side='left',padx=4)
        ttk.Button(scope,text='Exportar CSV',command=self.export_csv).pack(side='left',padx=4)
        main=ttk.Notebook(parent);main.grid(row=1,column=0,sticky='nsew')
        overview=ttk.Frame(main,padding=16);data=ttk.Frame(main);results=ttk.Frame(main);docs=ttk.Frame(main)
        for frame,title in [(overview,'Visão geral'),(data,'Dados e validação'),(results,'Resultados'),(docs,'Documentação')]:main.add(frame,text=title)
        ttk.Label(overview,text='Resumo da análise',style='Header.TLabel').pack(anchor='w')
        ttk.Label(overview,text='1  Importar e confirmar dados     2  Classificar combinações     3  Calcular e rever resultados',style='Subtle.TLabel').pack(anchor='w',pady=(6,18))
        cards=ttk.Frame(overview);cards.pack(fill='x')
        self._overview_values={}
        for index,(key,title) in enumerate([('members','Barras'),('cases','Envelopes ELU'),('ok','OK'),('check','Verificar'),('fail','Falha')]):
            card=ttk.LabelFrame(cards,text=title,padding=12);card.grid(row=0,column=index,sticky='ew',padx=4);cards.columnconfigure(index,weight=1)
            value=tk.StringVar(value='—');self._overview_values[key]=value
            ttk.Label(card,textvariable=value,font=('Segoe UI',20,'bold')).pack(anchor='w')
        self._overview_note=tk.StringVar(value='Importe uma tabela para iniciar. Os resultados serão apresentados após o cálculo.')
        ttk.Label(overview,textvariable=self._overview_note,wraplength=680,justify='left').pack(anchor='w',pady=20)
        ttk.Button(overview,text='Consultar resultados',command=lambda:main.select(results)).pack(anchor='w')
        def notebook(host):
            book=ttk.Notebook(host);book.pack(fill='both',expand=True);return book
        def page(book,attr,title):
            frame=ttk.Frame(book);setattr(self,attr,frame);book.add(frame,text=title);return frame
        db=notebook(data);rb=notebook(results);hb=notebook(docs)
        for attr,title,tree in [('tab_input','Tabela importada','tree_input'),('tab_env','Envelopes','tree_env'),('tab_validation','Validação','tree_validation')]:setattr(self,tree,self._make_tree(page(db,attr,title)))
        self._build_paste_tab(page(db,'tab_paste','Colar tabela'))
        for attr,title,tree in [('tab_summary','Resumo por viga','tree_summary'),('tab_results','Todas as verificações','tree_results'),('tab_failures','Incumprimentos','tree_failures'),('tab_shortlists','Seleção de armaduras','tree_shortlists')]:setattr(self,tree,self._make_tree(page(rb,attr,title)))
        self.report_txt=self._make_text_view(page(hb,'tab_report','Relatório da análise'))
        self._build_instructions_tab(page(hb,'tab_instructions','Como utilizar'))
        self.tree_notes=self._make_tree(page(hb,'tab_notes','Notas técnicas'))
        detail_frame=ttk.Frame(results);detail_frame.pack(fill='x',side='bottom')
        self._details=tk.Text(detail_frame,height=6,wrap='word',font=('Segoe UI',10),background='#f3f6fa',relief='flat',padx=12,pady=8)
        self._details.pack(fill='both',expand=True,side='left');scroll=ttk.Scrollbar(detail_frame,command=self._details.yview);scroll.pack(side='right',fill='y');self._details.configure(yscrollcommand=scroll.set);self._details.insert('1.0','Selecione uma linha para consultar os valores e o diagnóstico.');self._details.configure(state='disabled')
        self._main_navigation=main
        self.after(250,lambda:theme(self))

    def show(self,tree,df):
        original_show(self,tree,df)
        if df is not None and not df.empty:
            columns=list(df.columns)
            priority=[c for c in PRIORITY if c in columns]
            compact = tree in (self.tree_results,self.tree_summary,self.tree_failures)
            essential = priority+[c for c in ('m_pos_ed_kNm','m_neg_ed_kNm','v_ed_kN','t_ed_kNm','failure_reason') if c in columns and c not in priority]
            tree.configure(displaycolumns=essential if compact else priority+[c for c in columns if c not in priority])
            for col in columns:
                tree.heading(col,text=label(col),command=lambda c=col,t=tree:sort_tree(t,c))
                tree.column(col,width=min(260,max(115,len(label(col))*8)),anchor='w' if col in ('name','service_note','failure_reason') else 'center')
            for tag,color in [('even','#f4f7fb'),('OK','#e8f3ec'),('Verificar','#fff3d7'),('Falha','#fbe8e8')]:tree.tag_configure(tag,background=color)
            for index,item in enumerate(tree.get_children()):
                values=tree.item(item,'values');row=dict(zip(columns,values));state=row.get('status','')
                tree.item(item,tags=(state if state in ('OK','Verificar','Falha') else 'even' if index%2==0 else 'odd',))
            def detail(_event):
                selected=tree.selection()
                if not selected or not hasattr(self,'_details'):return
                row=dict(zip(columns,tree.item(selected[0],'values')))
                text='\n'.join(f'{label(c)}: {row[c]}' for c in priority+[c for c in columns if c not in priority] if str(row[c]).strip())
                self._details.configure(state='normal');self._details.delete('1.0','end');self._details.insert('1.0',text);self._details.configure(state='disabled')
            tree.bind('<<TreeviewSelect>>',detail)
        if hasattr(self,'_overview_values'):
            r=self.df_results
            stats={'members':r.member.nunique() if 'member' in r else 0,'cases':len(r)}
            stats.update({key:int(r.status.eq(state).sum()) if 'status' in r else 0 for key,state in [('ok','OK'),('check','Verificar'),('fail','Falha')]})
            for key,value in stats.items():self._overview_values[key].set(str(value) if len(r) else '—')
            source=str(self.input_file_path).replace('\\','/').rsplit('/',1)[-1] or 'Tabela colada'
            self._overview_note.set(f'{source}\n{len(self.df_clean):,} linhas importadas. '+('Análise disponível. Reveja os estados Verificar e Falha antes de exportar.' if len(r) else 'Confirme as combinações e os parâmetros antes de calcular.'))
    App._build_sidebar=sidebar;App._build_tabs=tabs;App.show_df=show


def sort_tree(tree,column):
    reverse=getattr(tree,'_sort_state',None)==(column,False)
    def key(item):
        value=tree.set(item,column)
        try:return (0,float(value))
        except (ValueError,TypeError):return (1,str(value).casefold())
    for index,item in enumerate(sorted(tree.get_children(),key=key,reverse=reverse)):tree.move(item,'',index)
    tree._sort_state=(column,reverse)


def theme(app):
    style=ttk.Style(app)
    style.configure('TFrame',background='#f8fafc')
    style.configure('TLabel',background='#f8fafc',foreground='#243247')
    style.configure('TLabelframe',background='#f8fafc')
    style.configure('Treeview',rowheight=29,background='white',fieldbackground='white')
    style.configure('Treeview.Heading',background='#e6ebf1',foreground='#243247',padding=(8,9))
    style.configure('Primary.TButton',background='#204c6b',foreground='white')
    style.map('Primary.TButton',background=[('active','#16394f')])


def validate_axes(moment,shear,torsion):
    """The section model uses local X as its longitudinal/axial direction."""
    if torsion not in ('MX','Nenhuma'):
        return 'No modelo com X longitudinal e FX axial, a torção é MX. Confirme os eixos locais antes de calcular.'
    expected={'MY':'FZ','MZ':'FY'}.get(moment)
    if expected and shear != expected:
        return f'A flexão {moment} associa-se ao corte {expected}. Confirme os eixos locais e a orientação da secção; não misture planos de flexão.'
    return None
