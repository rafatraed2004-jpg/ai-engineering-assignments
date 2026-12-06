const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync('app.js','utf8');
const storage = new Map();
function openPage({ rejectWrites = false } = {}){
 const ids = ['#quote','#author','#favorite','#favorites','#next'];
 const elements = Object.fromEntries(ids.map(id=>[id,{textContent:'',children:[],setAttribute(k,v){this[k]=v;},replaceChildren(...v){this.children=v;}}]));
 vm.runInNewContext(source,{document:{querySelector:s=>elements[s],createElement:()=>({textContent:''})},localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>{if(rejectWrites) throw new Error('Storage unavailable');storage.set(k,v);}},Math:Object.create(Math)});
 return elements;
}
let page=openPage();
assert.ok(page['#quote'].textContent); console.log('PASS: initial quote appears');
let original=page['#quote'].textContent; page['#next'].onclick(); assert.notEqual(page['#quote'].textContent,original); console.log('PASS: new quote differs');
page['#favorite'].onclick(); assert.equal(page['#favorite']['aria-pressed'],true); let favorite=page['#quote'].textContent; assert.equal(page['#favorites'].children[0].textContent,favorite); console.log('PASS: add favorite');
page['#favorite'].onclick(); assert.equal(page['#favorites'].children.length,0); console.log('PASS: remove favorite');
page['#favorite'].onclick(); page=openPage(); assert.equal(page['#favorites'].children[0].textContent,favorite); console.log('PASS: favorite persists across simulated reload');

storage.set('favoriteQuotes', '[0, 0, -1, 400, "1"]');
page = openPage();
assert.equal(page['#favorites'].children.length, 1);
console.log('PASS: duplicate and invalid saved IDs are ignored');

storage.set('favoriteQuotes', 'not-json');
page = openPage({ rejectWrites: true });
assert.equal(page['#favorites'].children.length, 0);
page['#favorite'].onclick();
assert.equal(page['#favorite']['aria-pressed'], true);
assert.equal(page['#favorites'].children.length, 1);
console.log('PASS: corrupt data and write errors allow session favorites');
