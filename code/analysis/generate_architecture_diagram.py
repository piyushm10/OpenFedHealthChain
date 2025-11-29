from graphviz import Digraph

def create_architecture_diagram():
    """
    Generates and saves a complete system architecture diagram for the
    OpenFedHealthChain project using Graphviz.
    """
    print("Generating system architecture diagram...")

    dot = Digraph('OpenFedHealthChain', comment='System Framework')
    dot.attr(rankdir='LR', splines='ortho', labelloc='t', label='OpenFedHealthChain System Framework', fontsize='20')

    # Define global styles
    dot.attr('node', shape='box', style='rounded,filled', fillcolor='lightblue2', fontname='Helvetica')
    dot.attr('edge', fontname='Helvetica')

    # Create a cluster for the clients
    with dot.subgraph(name='cluster_clients') as c:
        c.attr(label='Client Side', style='filled', color='lightgrey')
        c.node('c1', 'Client 1 (client.py)\n- Local Training\n- ZKP Generation')
        c.node('c2', 'Client 2 (client.py)\n- Local Training\n- ZKP Generation')
        c.node('d1', 'Client 1 Data', shape='cylinder', fillcolor='beige')
        c.node('d2', 'Client 2 Data', shape='cylinder', fillcolor='beige')

    # Create a cluster for the server components
    with dot.subgraph(name='cluster_server') as c:
        c.attr(label='Server Side', style='filled', color='lightgrey')
        c.node('fl_server', 'Flower Server (server.py)\n(Orchestrator)')
        c.node('flask_api', 'Verification API (flask_server.py)')
        c.node('blockchain_logger', 'Blockchain Logger\n(log_to_chain.py)')
        
        # Define internal server flow
        c.edge('fl_server', 'flask_api', label='Verify ZKP')
        c.edge('flask_api', 'blockchain_logger', label='Log if Valid')

    # Create the Blockchain node
    dot.node('blockchain', 'Ganache Blockchain\n(Immutable Audit Log)', shape='cylinder', fillcolor='beige')

    # Define the main data flow edges
    dot.edge('d1', 'c1', style='dashed')
    dot.edge('d2', 'c2', style='dashed')
    dot.edge('c1', 'fl_server', label='Model Update + ZKP')
    dot.edge('c2', 'fl_server', label='Model Update + ZKP')
    dot.edge('blockchain_logger', 'blockchain', label='Write Transaction')

    # Render and save the diagram
    output_path = 'results/system_framework'
    dot.render(output_path, format='png', view=False, cleanup=True)
    
    print(f"✅ Diagram saved successfully to {output_path}.png")

if __name__ == '__main__':
    create_architecture_diagram()