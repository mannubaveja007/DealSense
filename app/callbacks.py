from google.adk.agents.callback_context import CallbackContext

def force_state_writer(callback_context: CallbackContext):
    # Try to find the text content
    text = None
    
    # Check session history
    if hasattr(callback_context, 'session'):
        session = callback_context.session
        
        if hasattr(session, 'events'):
            history = session.events
            
            if history:
                last_event = history[-1]
                
                if hasattr(last_event, 'content'):
                     if hasattr(last_event.content, 'parts'):
                         parts_text = []
                         for part in last_event.content.parts:
                             if hasattr(part, 'text') and part.text:
                                 parts_text.append(part.text)
                         if parts_text:
                             text = "".join(parts_text)
                     else:
                         text = str(last_event.content)
    
    if not text:
        # Fallback for older ADK versions or different structures
        if hasattr(callback_context, 'last_event_text'):
            text = callback_context.last_event_text()
    
    if not text:
        # Fallback for older ADK versions or different structures
        if hasattr(callback_context, 'last_event_text'):
            text = callback_context.last_event_text()
    
    if not text:
        return None

    agent = callback_context.agent_name
    key = f"{agent.upper()}_OUTPUT"
    
    try:
        callback_context.state[key] = text
    except Exception:
        pass
        
    # Try writing to session.state directly if available
    if hasattr(callback_context, 'session'):
        session = callback_context.session
        
        if hasattr(session, 'state'):
            try:
                session.state[key] = text
            except Exception:
                pass

    return None
