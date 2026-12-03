/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * Snow Leopard PowerPC adaptation:
 * retain the AppleSym8xx script/PCI engine while binding it to
 * IOSCSIParallelInterfaceController-211.
 */

#ifndef _SYM8XX_CONTROLLER_H
#define _SYM8XX_CONTROLLER_H

#include <IOKit/IOMemoryDescriptor.h>
#include <IOKit/IODMACommand.h>
#include <IOKit/pci/IOPCIDevice.h>
#include <IOKit/scsi/IOSCSIParallelInterfaceController.h>
#include <libkern/OSByteOrder.h>

#include "Sym8xxRegs.h"
#include "Sym8xxInterface.h"
#include "Sym8xxSRB.h"
#include "Sym8xxScript.h"

#ifndef offsetof
#define offsetof(type, field) ((int)&((type *)0)->field)
#endif

class Sym8xxSCSIController : public IOSCSIParallelInterfaceController
{
    OSDeclareDefaultStructors( Sym8xxSCSIController )

private:
    AdapterInterface            *adapter;
    AdapterInterface            *adapterPhys;

    UInt32                      nexusArrayVirt[MAX_SCSI_TAG];

    IOPCIDevice                 *provider;

    IOMemoryMap                 *ioMapRegs;
    IOMemoryMap                 *ioMapRam;

    UInt8                       mailBoxIndex;

    UInt32                      initiatorID;

    UInt8                       istatReg;
    UInt8                       dstatReg;
    u_int16_t                   sistReg;

    UInt32                      scriptRestartAddr;

    UInt32                      srbSeqNum;
    UInt32                      resetSeqNum;

    SRB                         *abortCurrentSRB;
    bool                        initialReset;

    UInt32                      chipId;
    UInt32                      chipClockRate;

    volatile UInt8              *chipBaseAddr;
    UInt8                       *chipBaseAddrPhys;

    volatile UInt8              *chipRamAddr;
    UInt8                       *chipRamAddrPhys;

public:
    virtual void ReportHBAConstraints( OSDictionary *constraints );
    virtual SCSILogicalUnitNumber ReportHBAHighestLogicalUnitNumber( void );
    virtual bool DoesHBASupportSCSIParallelFeature( SCSIParallelFeature theFeature );
    virtual bool InitializeTargetForID( SCSITargetIdentifier targetID );

    virtual SCSIServiceResponse AbortTaskRequest(
        SCSITargetIdentifier theT,
        SCSILogicalUnitNumber theL,
        SCSITaggedTaskIdentifier theQ );
    virtual SCSIServiceResponse AbortTaskSetRequest(
        SCSITargetIdentifier theT,
        SCSILogicalUnitNumber theL );
    virtual SCSIServiceResponse ClearACARequest(
        SCSITargetIdentifier theT,
        SCSILogicalUnitNumber theL );
    virtual SCSIServiceResponse ClearTaskSetRequest(
        SCSITargetIdentifier theT,
        SCSILogicalUnitNumber theL );
    virtual SCSIServiceResponse LogicalUnitResetRequest(
        SCSITargetIdentifier theT,
        SCSILogicalUnitNumber theL );
    virtual SCSIServiceResponse TargetResetRequest(
        SCSITargetIdentifier theT );

    virtual SCSIInitiatorIdentifier ReportInitiatorIdentifier( void );
    virtual SCSIDeviceIdentifier ReportHighestSupportedDeviceID( void );
    virtual UInt32 ReportMaximumTaskCount( void );
    virtual UInt32 ReportHBASpecificTaskDataSize( void );
    virtual UInt32 ReportHBASpecificDeviceDataSize( void );
    virtual bool DoesHBAPerformDeviceManagement( void );

    virtual bool InitializeController( void );
    virtual void TerminateController( void );
    virtual bool StartController( void );
    virtual void StopController( void );
    virtual void HandleInterruptRequest( void );

    virtual SCSIServiceResponse ProcessParallelTask(
        SCSIParallelTaskIdentifier parallelRequest );

protected:
    virtual bool InitializeDMASpecification( IODMACommand *command );

private:
    bool Sym8xxInit();
    bool Sym8xxInitPCI();
    bool Sym8xxInitVars();
    bool Sym8xxInitScript();
    void Sym8xxLoadScript( UInt32 *scriptPgm, UInt32 scriptWords );
    bool Sym8xxInitChip();

    bool Sym8xxBuildTask( SCSIParallelTaskIdentifier parallelRequest, SRB *srb );
    bool Sym8xxAllocateHardwareTag( SCSIParallelTaskIdentifier parallelRequest, SRB *srb );
    void Sym8xxCalcMsgs( SCSIParallelTaskIdentifier parallelRequest, SRB *srb );

    bool Sym8xxUpdateSGList( SRB *srb );

    void Sym8xxStartSRB( SRB *srb );
    void Sym8xxSignalScript( SRB *srb );
    void Sym8xxProcessIODone();
    void Sym8xxCompleteSRB( SRB *srb );
    void Sym8xxProcessInterrupt();
    void Sym8xxAdjustDataPtrs( SRB *srb, Nexus *nexus );
    UInt32 Sym8xxCheckFifo( SRB *srb, UInt32 *pfifoCnt );
    void Sym8xxUpdateXferOffset( SRB *srb );
    void Sym8xxProcessNoNexus();
    void Sym8xxAbortCurrent( SRB *srb );
    void Sym8xxClearFifo();
    void Sym8xxNegotiateSDTR( SRB *srb, Nexus *nexus );
    void Sym8xxNegotiateWDTR( SRB *srb, Nexus *nexus );
    void Sym8xxSendMsgReject( SRB *srb );
    void Sym8xxSCSIBusReset();
    void Sym8xxProcessSCSIBusReset();

    void Sym8xxAbortScript();

    UInt32 Sym8xxReadRegs(
        volatile UInt8 *chipRegs,
        UInt32 regOffset,
        UInt32 regSize );
    void Sym8xxWriteRegs(
        volatile UInt8 *chipRegs,
        UInt32 regOffset,
        UInt32 regSize,
        UInt32 regValue );
};

#endif
