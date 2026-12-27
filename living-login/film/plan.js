// One plan for picture and sound. Times in seconds.
var DUR=54,PORTAL=45,END=49;
var EV=[],keys=(t,id,s,d)=>{[...s].forEach((c,i)=>EV.push([t+i*d+((i*7)%3)*.012,'type',id,c]))};
// sign in
keys(3,'si-email','leyla@nordhafen.example',.1);EV.push([5.5,'focus','si-pw']);keys(5.7,'si-pw','harbour lights 27',.11);EV.push([7.9,'go','sign-in']);
// two-step: phone, then code
EV.push([9.2,'tab','phone'],[11.2,'tab','app']);keys(11.56,'ts-code','360360',.3);
// sign up, email code, second lock, spare keys
EV.push([17,'jump','sign-up'],[17.02,'clear','su-email']);keys(17.5,'su-name','Leyla Hartmann',.06);keys(18.6,'su-email','leyla@nordhafen.example',.07);EV.push([20.35,'focus','su-pw']);keys(20.5,'su-pw','seven boats 27',.13);EV.push([22.9,'go','sign-up']);
keys(24.3,'ve-code','360360',.22);keys(28,'sm-code','360360',.25);EV.push([31.6,'tick','rc-ok'],[32.3,'press','recovery-codes']);
// reset
EV.push([33,'jump','forgot'],[33.02,'clear','fo-email']);keys(33.5,'fo-email','leyla@nordhafen.example',.065);EV.push([35.3,'go','forgot']);
keys(36.5,'re-code','360360',.2);keys(39,'np-pw','seven quiet boats 7',.1);EV.push([41.5,'go','new-password'],[45,'jump','portal']);
EV.sort((a,b)=>a[0]-b[0]);
var CAP=[[.25,2.8,'Login pages are boring. \nSo we fixed it.'],[3,5.4,'Every key sends out light.'],[5.6,8.3,'It looks away from your password.'],[8.7,11.1,'Then it checks it’s really you.'],[11.25,13.9,'By phone or by code.'],[14.45,16.85,'One full turn. You’re in.'],
[17.1,20.1,'New here? Same feeling.'],[20.3,23.2,'Every rule you meet stands up.'],[23.8,26.3,'A code confirms your email.'],[26.8,30.2,'One scan adds a second lock.'],[30.6,32.85,'And spare keys, just in case.'],
[33.1,35.8,'Forgot your password?'],[36.2,38.5,'One code gets you back.'],[38.8,41.9,'Pick a new one.'],[42.4,44.85,'Another full turn. Done.'],[45.1,48.95,'And this is what opens.']];
// t, scale, focus x, focus y, rotateX, rotateY, rotateZ, screen y, cut
var CAM=[[0,2.25,190,-300,34,-24,9,60],[1.5,1.9,150,-230,26,-18,6,60],[3,1,0,0,0,0,0,60],[4,1.16,-20,-110,9,10,-2,70],[5.4,1.16,10,-60,7,-9,2,70],[6.2,1.12,20,40,-8,-12,2,60],[7.7,1.05,0,30,-5,10,-1,60],[8.8,1.05,0,0,0,0,0,50],
[9.8,1.12,0,-20,8,-10,2,60],[11.1,1.06,0,0,4,8,-1,60],[11.8,1.2,0,-50,11,10,-3,60],[13.3,1.16,0,-40,8,-9,2,60],[14.3,1.1,0,0,0,0,0,50],[14.95,.86,0,0,0,0,0,50],[16.8,1.02,0,0,4,-6,0,50],
[17.8,1,0,0,7,12,-2,75],[20.2,1.02,0,-10,5,-9,1,75],[21,1.12,0,80,-8,-10,2,70],[22.8,1.08,0,70,-6,9,-1,70],[23.8,1.05,0,0,0,0,0,50],[25.4,1.14,0,-20,9,-10,2,60],[26.8,1.02,0,0,0,0,0,55],[27.6,1.14,-20,-50,9,11,-2,60],[29.6,1.1,0,0,-5,-9,1,60],[30.8,1,0,0,0,0,0,60],[32.8,1.06,0,0,6,8,-1,60],
[34,1.14,0,0,9,-11,2,55],[35.8,1.08,0,0,4,8,-1,55],[37.2,1.16,0,-20,9,10,-2,60],[38.8,1.04,0,0,0,0,0,55],[40,1.14,0,-20,-8,-10,2,60],[41.6,1.08,0,0,-4,8,-1,55],[42.4,1.05,0,0,0,0,0,50],[42.95,.86,0,0,0,0,0,50],[44.9,1.02,0,0,4,-6,0,50],
[45,.5,0,0,16,0,0,200,1],[45.8,.66,0,0,0,0,0,145],[49.5,.68,0,0,0,0,0,145]];
