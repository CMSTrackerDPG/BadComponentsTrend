#!/usr/bin/python3
import json
import argparse
import ROOT
import math
import sys
import os
import runregistry
import statistics
from array import array
ROOT.gROOT.SetBatch(1) 


parser = argparse.ArgumentParser(description='Extract runs list filtering with DCS informations.',prog='DCSonly')
parser.add_argument('-d','--dataset', dest='dset', type=str, action='store', default='Prompt',
                    help='Dataset for which the plot will be created')
parser.add_argument('-m','--min', dest='minrun', type=int, action='store',default=342000,
                    help='Minimum run number to be included in the plot')
parser.add_argument('-M','--max', dest='maxrun', type=int, action='store',default=999999,
                    help='Maximum run number to be included in the plot')
parser.add_argument('-y','--year', dest='year', type=int, action='store', default=2024,
                    help='Year to analyze')
parser.add_argument('-g','--good', dest='good', action='store_true',
                    help='Use only runs flagged GOOD on RR')

args = parser.parse_args()
headers = {"content-type": "application/x-www-form-urlencoded"}

globalpath=("/eos/cms/store/group/tracker-cctrack/www/HDQM/v4/alljsons/%d" % args.year)

ymax=15


def getGoodRuns(dset,rmin,rmax):
    rrfilter={
        "and": [
            {"rr_attributes.class": {"=": "Collisions22"}},
            {"name": {"like": ("%%%s%%" % dset)}},
#            {"triplet_summary.tracker-track.GOOD": {">": 0}},
#            {"triplet_summary.tracker-pixel.GOOD": {">": 0}},
            {"triplet_summary.tracker-strip.GOOD": {">": 0}},
            {"run_number": {">": ("%d" % rmin)}},
            {"run_number": {"<": ("%d" % rmax)}}
        ]}
    print(rrfilter)
    datasets = runregistry.get_datasets(filter=rrfilter,ignore_filter_transformation=True)
    outlist=[]
    for run in datasets:
        outlist.append(run['run_number'])
    return outlist



def getData(subdet,path,goodlist):
    f=open(("%s/BadStripsFraction_%s.json" % (path,subdet)))
    raw=json.load(f)
    data={}
    for item in raw[("BadStripsFraction_%s" % subdet)]:
        if args.good:
            if int(item["run"]) in goodlist:
                data[item["run"]]=item["y"]
        else:
            if int(item["run"])>= args.minrun and int(item["run"])<= args.maxrun:
                data[item["run"]]=item["y"]
    return data

def getRunDuration(path):
    f=open(("%s/Run_LHCFill_RunDuration.json" % path))
    raw=json.load(f)
    data={}
    fill={}
    for item in raw["Run_LHCFill_RunDuration.json"]:
        data[int(item["run"])]=item["rundur"]
        fill[int(item["run"])]=item["lhcfill"]
    return data,fill

def generateBinning(dur,control):
    bins=[0]
    idx=0
    for run in dur.keys():
        if run in control:
            bins.append(bins[idx]+dur[run])
            idx=idx+1
    return bins

def generateFill(fillList,control):
    fills={}
    first=True
    nbins=0
    afill=-999
    for run in fill.keys():
        if run in control:
            if first:
                afill=fill[run]
                first=False
                nbins=1
            elif fill[run]==afill:
                nbins=nbins+1
            else:
                fills[afill]=nbins
                afill=fill[run]
                nbins=nbins+1
        fills[afill]=nbins
    return fills


def draw_line(lines,x1,x2,y1,y2,width=1,style=1,color=1):
    from ROOT import TLine
    l=TLine(x1,y1,x2,y2)
    l.SetBit(ROOT.kCanDelete)
    l.SetLineWidth(width)
    l.SetLineStyle(style)
    l.SetLineColor(color)
    l.Draw()
    lines.append(l)

def drawLines(bins,fills):
    for idx in range(1,(len(bins)-1)):
        draw_line(linelist,bins[idx],bins[idx],0,ymax,1,2,ROOT.kGray+1)
    for fill in fills.keys():
        if fills[fill]!=(len(bins)-1):
            draw_line(linelist,bins[fills[fill]]-2,bins[fills[fill]]-2,0,ymax,2,3,ROOT.kGreen+1)

def drawRuler(bins):
    xran=bins[len(bins)-1]-bins[0]
    #print(xran)                                                                                                                                                                  
    if xran/10>1150:
        nls=math.ceil(xran/10/(23*50))*50
    else:
        nls=50
    #print(nls)                                                                                                                                                                   
    lenght=nls*23
    draw_line(linelist,bins[0]+xran/8,bins[0]+xran/8+lenght,ymax*0.95,ymax*0.95,2,1,ROOT.kBlack)
    draw_line(linelist,bins[0]+xran/8,bins[0]+xran/8,ymax*0.95,ymax*0.965,2,1,ROOT.kBlack)
    draw_line(linelist,bins[0]+xran/8+lenght,bins[0]+xran/8+lenght,ymax*0.95,ymax*0.965,2,1,ROOT.kBlack)
    t=ROOT.TPaveText((bins[0]+xran/8+lenght)*1.05,ymax*0.94,(bins[0]+xran/8+lenght)*1.3,ymax*0.975)
    t.AddText(("%d LS" % nls))
    t.SetBorderSize(0)
    t.SetFillStyle(0)
    t.Draw()
    linelist.append(t)

print("SiStrip Bad Components plot generation")
if args.dset=="Prompt":
    path=globalpath+"/Prompt/ZeroBias/Strips/DECO/"
elif args.dset=="Express":
    path=globalpath+"/StreamExpress/Strips/DECO/"
else:
    print("Not supported dataset")
    os.popen('cp Error.png current/SiStripBadComponents.png')
    sys.exit()
    sys.exit()
print(path)
linelist=[]
if args.good:
    goodruns=getGoodRuns(args.dset,args.minrun,args.maxrun)
else:
    goodruns=[]
tibdata=getData("TIB",path,goodruns)
tiddata=getData("TID",path,goodruns)
tobdata=getData("TOB",path,goodruns)
tecdata=getData("TEC",path,goodruns)
globaldata=getData("Global",path,goodruns)
rundur,fill=getRunDuration(globalpath)
binning=generateBinning(rundur,tibdata.keys())
fillList=generateFill(fill,tibdata.keys())
print(fillList)
print("Number of Bins: %d" % (len(binning)-1))
print("Global Run: %d" % len(globaldata.keys()))
print("TIB Run: %d" % len(tibdata.keys()))
print("TID Run: %d" % len(tiddata.keys()))
print("TOB Run: %d" % len(tobdata.keys()))
print("TEC Run: %d" % len(tecdata.keys()))

hGLOBAL=ROOT.TH1F("hGLOBAL",("%s dataset" % args.dset),len(binning)-1,array('d',binning))
hGLOBAL.GetYaxis().SetRangeUser(0,ymax)
hGLOBAL.GetYaxis().SetTitle("% of Bad Channels SiStrip")
hGLOBAL.GetXaxis().SetTickSize(0)
hGLOBAL.SetLineColor(ROOT.kRed+2)
hGLOBAL.SetLineWidth(4)
sgob=0.
ngob=0
for i,run in enumerate(globaldata.keys()):
    hGLOBAL.SetBinContent(i+1,globaldata[run])
    if globaldata[run] != 100:
        sgob += globaldata[run]*rundur[run]
        ngob += 1*rundur[run]
    if(rundur[run]>1200):
        hGLOBAL.GetXaxis().SetBinLabel(i+1,str(run))
    else:
        hGLOBAL.GetXaxis().SetBinLabel(i+1,"")
    if i==0:
        firstRun=run
    elif i==len(globaldata.keys())-1:
        lastRun=run
hGLOBAL.LabelsOption("v","X")

hTIB=ROOT.TH1F("hTIB","TIB Bad Components",len(binning)-1,array('d',binning))
hTIB.GetYaxis().SetRangeUser(0,ymax)
hTIB.GetYaxis().SetTitle("% of Bad Channels SiStrip")
hTIB.GetXaxis().SetTitle("Time (s)")
hTIB.SetLineColor(ROOT.kBlue+2)
hTIB.SetLineWidth(2)
stib=0.
ntib=0
for i,run in enumerate(tibdata.keys()):
    #print('{}\t{}\t{}'.format(run, i+1, tibdata[run]))
    if tibdata[run] != 100:
        stib += tibdata[run]*rundur[run]
        ntib += 1*rundur[run]
    hTIB.SetBinContent(i+1,tibdata[run])

hTID=ROOT.TH1F("hTID","TID Bad Components",len(binning)-1,array('d',binning))
hTID.GetYaxis().SetRangeUser(0,ymax)
hTID.GetYaxis().SetTitle("% of Bad Channels SiStrip")
hTID.GetXaxis().SetTitle("Time (s)")
hTID.SetLineColor(ROOT.kAzure+2)
hTID.SetLineWidth(2)
stid=0.
ntid=0
for i,run in enumerate(tiddata.keys()):
    if tiddata[run] != 100:
        stid += tiddata[run]*rundur[run]
        ntid += 1*rundur[run]
    hTID.SetBinContent(i+1,tiddata[run])

hTOB=ROOT.TH1F("hTOB","TOB Bad Components",len(binning)-1,array('d',binning))
hTOB.GetYaxis().SetRangeUser(0,ymax)
hTOB.GetYaxis().SetTitle("% of Bad Channels SiStrip")
hTOB.GetXaxis().SetTitle("Time (s)")
hTOB.SetLineColor(ROOT.kOrange+2)
hTOB.SetLineWidth(2)
stob=0.
ntob=0
for i,run in enumerate(tobdata.keys()):
    if tobdata[run] != 100:
        stob += tobdata[run]*rundur[run]
        ntob += 1*rundur[run]
    hTOB.SetBinContent(i+1,tobdata[run])

hTEC=ROOT.TH1F("hTEC","TEC Bad Components",len(binning)-1,array('d',binning))
hTEC.GetYaxis().SetRangeUser(0,ymax)
hTEC.GetYaxis().SetTitle("% of Bad Channels SiStrip")
hTEC.GetXaxis().SetTitle("Time (s)")
hTEC.SetLineColor(ROOT.kViolet+2)
hTEC.SetLineWidth(2)
stec=0
ntec=0
for i,run in enumerate(tecdata.keys()):
    if tecdata[run] != 100:
        stec += tecdata[run]*rundur[run]
        ntec += 1*rundur[run]
    hTEC.SetBinContent(i+1,tecdata[run])


c=ROOT.TCanvas("c","c",1800,1000)
c.SetGridy(1)
c.SetRightMargin(0.13)
ROOT.gStyle.SetOptStat(0)
hGLOBAL.Draw()
hTIB.Draw("same")
hTID.Draw("same")
hTOB.Draw("same")
hTEC.Draw("same")
#if ntib > 0:
print("TIB mean={}".format(hTIB.GetMean(), statistics.mean(hTIB), stib/ntib))
print("TID mean={}".format(hTID.GetMean()))
print(hTOB.GetMean())
print(hTEC.GetMean())
drawLines(binning,fillList)
drawRuler(binning)

leg=ROOT.TLegend(0.88,0.7,0.98,0.9)
leg.SetBorderSize(1)
leg.AddEntry("hGLOBAL","Global({}%)".format(round(sgob/ngob,1)),"l")
leg.AddEntry("hTIB","TIB({}%)".format(round(stib/ntib,1)),"l")
leg.AddEntry("hTID","TID({}%)".format(round(stid/ntid,1)),"l")
leg.AddEntry("hTOB","TOB({}%)".format(round(stob/ntob,1)),"l")
leg.AddEntry("hTEC","TEC({}%)".format(round(stec/ntec,1)),"l")
leg.Draw()

outdir="/eos/cms/store/group/tracker-cctrack/www/TrackerMapsReloaded/files/data/users/event_display/BadComponentsTrends/"
if args.good:
    c.SaveAs(("%s/SiStripBadComponents_%s_%d-%d_GOOD.pdf" %(outdir,args.dset,firstRun,lastRun)))
    c.SaveAs("current/SiStripBadComponents.png")
else:
    c.SaveAs(("%s/SiStripBadComponents_%s_%d-%d.pdf" %(outdir,args.dset,firstRun,lastRun)))
    c.SaveAs("current/SiStripBadComponents.png")
print("output files can be found on https://tkmaps.web.cern.ch/tkmaps/files/data/users/event_display/BadComponentsTrends/")
