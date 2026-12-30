"use strict";
const $=id=>document.getElementById(id);
const money=n=>new Intl.NumberFormat("en-CA",{style:"currency",currency:"CAD"}).format(n);
let state;
function reset(){
  state={account:$("scenario").value==="existing"?2:0, stage:0, discovered:false, loan:"not-started", request:false, returned:false, deferred:false};
  $("loan-amount").value="2500";
  render();
}
function go(stage){
  state.stage=stage;render();
  if(window.innerWidth<=800)$("stage-"+stage).scrollIntoView({behavior:"smooth",block:"nearest",inline:"center"});
}
function text(id,value){$(id).textContent=value}
function visible(id,value){$(id).hidden=!value}
function render(){
 const active=state.account===2,setup=state.account>=1,explored=state.discovered,amount=money(Number($("loan-amount").value)), ready=state.loan==="review",saved=state.loan==="saved",submitted=state.loan==="submitted";
 text("account-heading",active?"Your salary account is active":setup?"Your account is set up":"Set up your salary account");
 text("account-description",active?"This fictional account has received its first sample salary deposit.":setup?"A first salary deposit is the meaningful activation event in this concept.":"See how a customer might get started and reach their first meaningful value action.");
 text("account-balance",money(active?2800:0));text("account-state",active?"First sample deposit received":setup?"Set up · awaiting deposit":"Not yet set up · sample only");text("setup-state",setup?"Set up":"Not started");text("deposit-state",active?"Sample deposit received":"Not yet received");
 text("account-action",setup?"Simulate salary deposit":"Set up sample account");visible("account-action",!active);$("account-action").disabled=active;$("open-app").disabled=!active;
 text("home-balance",money(active?2800:0));text("home-state",active?"Salary account active · sample":"Complete sample setup first.");
 $("discover-loan").disabled=!active||state.stage===0;$("not-now").disabled=!active||state.stage===0;
 text("discover-loan",submitted?"View demo request":saved?"Resume saved request":"Explore personal loan");
 text("home-feedback",!active?"Complete salary account onboarding to explore the app.":submitted?"Sample request recorded. You can return to view its status.":saved?"Your sample request is saved for later.":state.deferred?"No loan selected. Your salary account remains available.":explored?"Browse or return to the personal loan concept when you choose.":"Your salary account is ready. Explore the optional product when you choose.");
 text("loan-heading",submitted?"Request status":ready?"Review your request":saved?"Saved for later":"Personal loan");
 text("loan-description",!explored?"Explore the product from the sample mobile home screen to begin.":submitted?"You can return to the app and revisit this status.":ready?"Review the illustrative amount before recording a sample request.":saved?"You can resume when convenient.":"Choose a fictional amount to explore this journey.");
 visible("loan-inputs",!ready&&!submitted&&!saved);$("loan-amount").disabled=!explored||state.stage!==2||submitted;$("review-loan").disabled=!explored||state.stage!==2;$("save-loan").disabled=!explored||state.stage!==2;
 visible("loan-result",ready||saved||submitted);
 if(ready){text("result-title",amount+" · sample request");text("result-description","Verify this illustrative amount. No rates, lender decision or credit assessment is being made.");$("loan-result").className="phone-result pending"}
 if(saved){text("result-title","Sample request saved");text("result-description","Nothing has been submitted. Return to the app whenever you choose.");$("loan-result").className="phone-result pending"}
 if(submitted){text("result-title","Demo request recorded");text("result-description","This is a fictional status only. No bank has received a request, and no loan was approved or funded.");$("loan-result").className="phone-result"}
 visible("submit-loan",ready);$("submit-loan").disabled=!ready||state.stage!==2;
 visible("back-loan",explored);$("back-loan").disabled=state.stage!==2;
 text("metric-activation",active?(state.account===2&&$("scenario").value==="existing"?"Previously active":"Sample deposit"):"Not yet");text("metric-discovery",explored?"Explored":"Not yet");text("metric-request",state.request?"Recorded":"Not yet");text("metric-return",state.returned?"Returned":"Not yet");
 document.querySelectorAll(".journey-stage").forEach((el,i)=>{el.classList.toggle("current",i===state.stage);if(i===state.stage)el.setAttribute("aria-current","step");else el.removeAttribute("aria-current")});
 text("step-status",["Salary account onboarding","Mobile app & discovery","Personal loan journey"][state.stage]);
}
$("scenario").addEventListener("change",reset);
$("restart").addEventListener("click",reset);
$("account-action").addEventListener("click",()=>{if(state.account<2)state.account++;render()});
$("open-app").addEventListener("click",()=>{if(state.account===2)go(1)});
$("discover-loan").addEventListener("click",()=>{if(state.account!==2)return;state.discovered=true;state.deferred=false;if(state.loan==="not-started"||state.loan==="saved")state.loan="draft";go(2)});
$("not-now").addEventListener("click",()=>{state.deferred=true;render()});
$("review-loan").addEventListener("click",()=>{if(state.discovered){state.loan="review";render()}});
$("save-loan").addEventListener("click",()=>{if(state.discovered){state.loan="saved";render()}});
$("submit-loan").addEventListener("click",()=>{if(state.loan==="review"){state.loan="submitted";state.request=true;render()}});
$("back-loan").addEventListener("click",()=>{state.returned=true;go(1)});
reset();
