#!/bin/bash

source /cvmfs/cms.cern.ch/cmsset_default.sh

EXECDIR="/data/users/event_display/dpgtkdqm/remotescripts/BadComponentsTrend/"
#updated on 13 Aug 2024 by AL
RELEASE=CMSSW_14_0_14

CMSSWDIR=$EXECDIR$RELEASE/src/

cd $CMSSWDIR
echo "CMSSW area:"$PWD
eval `scramv1 runtime -sh`

cd $EXECDIR
echo "Exec area:"$PWD


if (($#==1))
then
    Dataset=$1
    echo "Dataset: "$Dataset" - All runs"
    echo "------------------------------------------------------------------------"
    python3 makeSiStripBadComponentsPlot.py -d $Dataset
    echo "------------------------------------------------------------------------"
    python3 makePixelBadComponentsPlot.py -d $Dataset
elif (($#==2))
then
    Dataset=$1
    Year=$2
    echo "Dataset: "$Dataset" - Year : "$Year
    echo "------------------------------------------------------------------------"
    python3 makeSiStripBadComponentsPlot.py -d $Dataset -y $Year
    echo "------------------------------------------------------------------------"
    python3 makePixelBadComponentsPlot.py -d $Dataset -y $Year
elif (($#==3))
then
    Dataset=$1
    Year=$2
    StartRun=$3
    echo "Dataset: "$Dataset" - Year : "$Year" - Start Run: "$StartRun
    echo "------------------------------------------------------------------------"
    python3 makeSiStripBadComponentsPlot.py -d $Dataset -y $Year --min $StartRun
    echo "------------------------------------------------------------------------"
    python3 makePixelBadComponentsPlot.py -d $Dataset -y $Year --min $StartRun
elif (($#==4))
then
    Dataset=$1
    Year=$2
    StartRun=$3
    StopRun=$4
    echo "Dataset: "$Dataset" - Year : "$Year" - Start Run: "$StartRun" - End Run : "$StopRun
    echo "------------------------------------------------------------------------"
    python3 makeSiStripBadComponentsPlot.py -d $Dataset -y $Year --min $StartRun --max $StopRun
    echo "------------------------------------------------------------------------"
    python3 makePixelBadComponentsPlot.py -d $Dataset -y $Year --min $StartRun --max $StopRun
else
    echo "At least 1 parameter needed: Dataset"
    echo "..if 2 parameters: Dataset, Year"
    echo "..if 3 parameters: Dataset, Year, Start run"
    echo "..if 4 parameters: Dataset, Year, Start run, Stop run"
fi

#echo "Moving output files to https://tkmaps.web.cern.ch/tkmaps/files/data/users/event_display/BadComponentsTrends/"
#cp plots/*.pdf /eos/cms/store/group/tracker-cctrack/www/TrackerMapsReloaded/files/data/users/event_display/BadComponentsTrends/
