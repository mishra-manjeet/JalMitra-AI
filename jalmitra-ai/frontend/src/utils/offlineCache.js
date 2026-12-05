export function cache(key,data){localStorage.setItem(`jalmitra:${key}`,JSON.stringify({data,cachedAt:new Date().toISOString()}))}
export function readCache(key){try{const x=JSON.parse(localStorage.getItem(`jalmitra:${key}`));return x?.data||null}catch{return null}}
