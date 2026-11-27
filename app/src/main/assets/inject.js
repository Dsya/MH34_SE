(function(){
  if(window.__mhse)return;window.__mhse=1;
  var oc=HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click=function(){
    var a=this;
    if(a.download&&a.href&&a.href.indexOf('blob:')===0){
      var x=new XMLHttpRequest();x.open('GET',a.href,true);x.responseType='blob';
      x.onload=function(){
        var r=new FileReader();
        r.onloadend=function(){
          var s=String(r.result),i=s.indexOf(',')+1,B=window.MHBridge,n=262144;
          B.begin(a.download);
          for(var p=i;p<s.length;p+=n)B.chunk(s.substring(p,Math.min(p+n,s.length)));
          B.end();
        };
        r.readAsDataURL(x.response);
      };
      x.send();return;
    }
    return oc.apply(this,arguments);
  };
})();
