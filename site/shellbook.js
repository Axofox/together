// The sea shells' names, collections, colours and chances, shared with tools/shells.py. Without the file there are no shells, and the rest of the game stays as it is.
export const SHELL_BOOK = await fetch('./shells.json').then(r => r.json()).catch(e => { console.warn('No shells', e); return { chances: {}, collections: {}, kinds: {} }; });
