  var T = window.Tango, h = React.createElement;
  ReactDOM.createRoot(document.getElementById('root')).render((function(){ var S=React.useState; function Demo(){var a=S('home'); return h(T.TabBar,{active:a[0],onChange:a[1]});} return h(Demo); })());
