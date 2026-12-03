/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * Snow Leopard PowerPC client/task adaptation for IOSCSIParallelFamily-211.
 */

#include "Sym8xxController.h"

#define super IOSCSIParallelInterfaceController

#define kSym8xxMaximumSegmentByteCount 0x00ffffffU
#define kSym8xxMaximumDataSegments    64U
#define kSym8xxMaximumTasks           128U

static void
Sym8xxSetConstraint ( OSDictionary *constraints, const char *key, UInt64 value )
{
    OSNumber *number = OSNumber::withNumber ( value, 64 );
    if ( number != NULL )
    {
        constraints->setObject ( key, number );
        number->release ( );
    }
}

void
Sym8xxSCSIController::ReportHBAConstraints ( OSDictionary *constraints )
{
    super::ReportHBAConstraints ( constraints );

    Sym8xxSetConstraint ( constraints, kIOMaximumSegmentCountReadKey,
                          kSym8xxMaximumDataSegments );
    Sym8xxSetConstraint ( constraints, kIOMaximumSegmentCountWriteKey,
                          kSym8xxMaximumDataSegments );
    Sym8xxSetConstraint ( constraints, kIOMaximumSegmentByteCountReadKey,
                          kSym8xxMaximumSegmentByteCount );
    Sym8xxSetConstraint ( constraints, kIOMaximumSegmentByteCountWriteKey,
                          kSym8xxMaximumSegmentByteCount );
    Sym8xxSetConstraint ( constraints, kIOMaximumSegmentAddressableBitCountKey, 32 );
    Sym8xxSetConstraint ( constraints, kIOMinimumSegmentAlignmentByteCountKey, 4 );
}

SCSILogicalUnitNumber
Sym8xxSCSIController::ReportHBAHighestLogicalUnitNumber ( void )
{
    return MAX_SCSI_LUNS - 1;
}

bool
Sym8xxSCSIController::DoesHBASupportSCSIParallelFeature (
    SCSIParallelFeature theFeature )
{
    switch ( theFeature )
    {
        case kSCSIParallelFeature_WideDataTransfer:
            return true;

        case kSCSIParallelFeature_SynchronousDataTransfer:
            return chipId == kChipIdSym875;

        default:
            return false;
    }
}

bool
Sym8xxSCSIController::InitializeTargetForID ( SCSITargetIdentifier targetID )
{
    return targetID < MAX_SCSI_TARGETS;
}

SCSIServiceResponse
Sym8xxSCSIController::AbortTaskRequest (
    SCSITargetIdentifier,
    SCSILogicalUnitNumber,
    SCSITaggedTaskIdentifier )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIServiceResponse
Sym8xxSCSIController::AbortTaskSetRequest (
    SCSITargetIdentifier,
    SCSILogicalUnitNumber )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIServiceResponse
Sym8xxSCSIController::ClearACARequest (
    SCSITargetIdentifier,
    SCSILogicalUnitNumber )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIServiceResponse
Sym8xxSCSIController::ClearTaskSetRequest (
    SCSITargetIdentifier,
    SCSILogicalUnitNumber )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIServiceResponse
Sym8xxSCSIController::LogicalUnitResetRequest (
    SCSITargetIdentifier,
    SCSILogicalUnitNumber )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIServiceResponse
Sym8xxSCSIController::TargetResetRequest ( SCSITargetIdentifier )
{
    return kSCSIServiceResponse_FUNCTION_REJECTED;
}

SCSIInitiatorIdentifier
Sym8xxSCSIController::ReportInitiatorIdentifier ( void )
{
    return kHostAdapterSCSIId;
}

SCSIDeviceIdentifier
Sym8xxSCSIController::ReportHighestSupportedDeviceID ( void )
{
    return MAX_SCSI_TARGETS - 1;
}

UInt32
Sym8xxSCSIController::ReportMaximumTaskCount ( void )
{
    return kSym8xxMaximumTasks;
}

UInt32
Sym8xxSCSIController::ReportHBASpecificTaskDataSize ( void )
{
    return sizeof ( SRB );
}

UInt32
Sym8xxSCSIController::ReportHBASpecificDeviceDataSize ( void )
{
    return 0;
}

bool
Sym8xxSCSIController::DoesHBAPerformDeviceManagement ( void )
{
    return false;
}

bool
Sym8xxSCSIController::InitializeDMASpecification ( IODMACommand *command )
{
    return command->initWithSpecification (
        kIODMACommandOutputHost32,
        32,
        kSym8xxMaximumSegmentByteCount,
        IODMACommand::kMapped,
        0,
        4 );
}

SCSIServiceResponse
Sym8xxSCSIController::ProcessParallelTask (
    SCSIParallelTaskIdentifier parallelRequest )
{
    SRB *srb = ( SRB * ) GetHBADataPointer ( parallelRequest );

    if ( srb == NULL )
        return kSCSIServiceResponse_SERVICE_DELIVERY_OR_TARGET_FAILURE;

    bzero ( srb, sizeof ( SRB ) );

    if ( Sym8xxBuildTask ( parallelRequest, srb ) == false )
    {
        if ( srb->dmaPrepared && srb->dmaCommand != NULL )
        {
            srb->dmaCommand->complete ( );
            srb->dmaPrepared = false;
        }
        return kSCSIServiceResponse_SERVICE_DELIVERY_OR_TARGET_FAILURE;
    }

    Sym8xxCalcMsgs ( parallelRequest, srb );

    srb->nexus.ppSGList = ( SGEntry * ) OSSwapHostToLittleInt32 (
        ( UInt32 ) &srb->srbPhys->nexus.sgListData[2] );

    if ( Sym8xxUpdateSGList ( srb ) == false )
    {
        if ( srb->dmaPrepared && srb->dmaCommand != NULL )
        {
            srb->dmaCommand->complete ( );
            srb->dmaPrepared = false;
        }

        adapter->nexusPtrsVirt[srb->tag] = ( Nexus * ) -1;
        adapter->nexusPtrsPhys[srb->tag] = ( Nexus * ) -1;

        return kSCSIServiceResponse_SERVICE_DELIVERY_OR_TARGET_FAILURE;
    }

    Sym8xxStartSRB ( srb );
    return kSCSIServiceResponse_Request_In_Process;
}

bool
Sym8xxSCSIController::Sym8xxBuildTask (
    SCSIParallelTaskIdentifier parallelRequest,
    SRB *srb )
{
    IOMemoryDescriptor *hbaDescriptor;
    IOPhysicalAddress64 physicalAddress;
    SCSICommandDescriptorBlock cdb;
    UInt64 requestedCount;
    UInt64 bufferOffset;
    UInt8 cdbLength;
    UInt8 direction;

    hbaDescriptor = GetHBADataDescriptor ( parallelRequest );
    if ( hbaDescriptor == NULL )
        return false;

    physicalAddress = hbaDescriptor->getPhysicalAddress ( );
    if ( physicalAddress > 0xffffffffULL )
        return false;

    srb->parallelTask = parallelRequest;
    srb->srbPhys = ( SRB * ) ( UInt32 ) physicalAddress;
    srb->srbAdapterStatus = kSym8xxAdapterStatusSuccess;
    srb->srbSCSIStatus = kSCSITaskStatus_GOOD;

    if ( GetTargetIdentifier ( parallelRequest ) >= MAX_SCSI_TARGETS )
        return false;

    if ( GetLogicalUnitNumber ( parallelRequest ) >= MAX_SCSI_LUNS )
        return false;

    srb->target = ( UInt8 ) GetTargetIdentifier ( parallelRequest );
    srb->lun = ( UInt8 ) GetLogicalUnitNumber ( parallelRequest );
    srb->nexus.targetParms.target = srb->target;

    if ( Sym8xxAllocateHardwareTag ( parallelRequest, srb ) == false )
        return false;

    cdbLength = GetCommandDescriptorBlockSize ( parallelRequest );
    if ( cdbLength == 0 || cdbLength > sizeof ( srb->nexus.cdbData ) )
        return false;

    bzero ( &cdb, sizeof ( cdb ) );
    if ( GetCommandDescriptorBlock ( parallelRequest, &cdb ) == false )
        return false;

    srb->nexus.cdb.ppData = OSSwapHostToLittleInt32 (
        ( UInt32 ) &srb->srbPhys->nexus.cdbData );
    srb->nexus.cdb.length = OSSwapHostToLittleInt32 ( cdbLength );
    bcopy ( &cdb, &srb->nexus.cdbData, cdbLength );

    requestedCount = GetRequestedDataTransferCount ( parallelRequest );
    if ( requestedCount > 0xffffffffULL )
        return false;

    srb->xferCount = ( UInt32 ) requestedCount;
    srb->xferOffset = 0;
    srb->xferOffsetPrev = 0;
    srb->xferDone = 0;

    direction = GetDataTransferDirection ( parallelRequest );
    switch ( direction )
    {
        case kSCSIDataTransfer_FromTargetToInitiator:
            srb->directionMask = 0x01000000;
            break;

        case kSCSIDataTransfer_FromInitiatorToTarget:
        case kSCSIDataTransfer_NoDataTransfer:
            srb->directionMask = 0x00000000;
            break;

        default:
            return false;
    }

    if ( srb->xferCount != 0 )
    {
        if ( GetDataBuffer ( parallelRequest ) == NULL )
            return false;

        srb->dmaCommand = GetDMACommand ( parallelRequest );
        if ( srb->dmaCommand == NULL )
            return false;

        bufferOffset = GetDataBufferOffset ( parallelRequest );
        if ( srb->dmaCommand->prepare (
                bufferOffset,
                requestedCount ) != kIOReturnSuccess )
        {
            srb->dmaCommand = NULL;
            return false;
        }

        srb->dmaPrepared = true;
    }

    srb->wideRequest = GetSCSIParallelFeatureNegotiation (
        parallelRequest,
        kSCSIParallelFeature_WideDataTransfer );

    srb->syncRequest = GetSCSIParallelFeatureNegotiation (
        parallelRequest,
        kSCSIParallelFeature_SynchronousDataTransfer );

    if ( srb->wideRequest != kSCSIParallelFeature_NoNegotiation )
        srb->srbCDBFlags |= kSym8xxCDBFlagsNegotiateWDTR;

    if ( srb->syncRequest != kSCSIParallelFeature_NoNegotiation )
        srb->srbCDBFlags |= kSym8xxCDBFlagsNegotiateSDTR;

    return true;
}

bool
Sym8xxSCSIController::Sym8xxAllocateHardwareTag (
    SCSIParallelTaskIdentifier parallelRequest,
    SRB *srb )
{
    UInt32 tag;

    if ( GetTaggedTaskIdentifier ( parallelRequest ) == kSCSIUntaggedTaskIdentifier )
    {
        tag = ( ( UInt32 ) srb->target << 3 ) | srb->lun;

        if ( adapter->nexusPtrsVirt[tag] != ( Nexus * ) -1 )
            return false;
    }
    else
    {
        for ( tag = MIN_SCSI_TAG; tag < MAX_SCSI_TAG; tag++ )
        {
            if ( adapter->nexusPtrsVirt[tag] == ( Nexus * ) -1 )
                break;
        }

        if ( tag == MAX_SCSI_TAG )
            return false;
    }

    srb->tag = ( UInt8 ) tag;
    srb->nexus.tag = ( UInt8 ) tag;
    return true;
}

void
Sym8xxSCSIController::Sym8xxCalcMsgs (
    SCSIParallelTaskIdentifier parallelRequest,
    SRB *srb )
{
    Nexus *nexus = &srb->nexus;
    Nexus *nexusPhys = &srb->srbPhys->nexus;
    UInt32 msgIndex = 0;
    SCSITaskAttribute attribute;

    nexus->msg.ppData = OSSwapHostToLittleInt32 (
        ( UInt32 ) &nexusPhys->msgData );

    /* IDENTIFY, disconnect permitted. */
    nexus->msgData[msgIndex++] = srb->lun | 0xC0;

    if ( GetTaggedTaskIdentifier ( parallelRequest ) != kSCSIUntaggedTaskIdentifier )
    {
        attribute = GetTaskAttribute ( parallelRequest );

        switch ( attribute )
        {
            case kSCSITask_ORDERED:
                nexus->msgData[msgIndex++] = kSCSIParallelMessage_ORDERED;
                break;

            case kSCSITask_HEAD_OF_QUEUE:
                nexus->msgData[msgIndex++] = kSCSIParallelMessage_HEAD_OF_QUEUE;
                break;

            case kSCSITask_ACA:
                nexus->msgData[msgIndex++] = kSCSIParallelMessage_ACA;
                break;

            case kSCSITask_SIMPLE:
            default:
                nexus->msgData[msgIndex++] = kSCSIParallelMessage_SIMPLE;
                break;
        }

        nexus->msgData[msgIndex++] = srb->tag;
    }

    if ( srb->srbCDBFlags & kSym8xxCDBFlagsNegotiateWDTR )
    {
        nexus->msgData[msgIndex++] = kSCSIParallelMessage_EXTENDED_MESSAGE;
        nexus->msgData[msgIndex++] = 2;
        nexus->msgData[msgIndex++] = kSCSIParallelMessage_WIDE_DATA_TRANSFER_REQUEST;
        nexus->msgData[msgIndex++] =
            ( srb->wideRequest == kSCSIParallelFeature_AttemptNegotiation ) ? 1 : 0;
    }

    if ( srb->srbCDBFlags & kSym8xxCDBFlagsNegotiateSDTR )
    {
        nexus->msgData[msgIndex++] = kSCSIParallelMessage_EXTENDED_MESSAGE;
        nexus->msgData[msgIndex++] = 3;
        nexus->msgData[msgIndex++] =
            kSCSIParallelMessage_SYNCHONOUS_DATA_TRANSFER_REQUEST;

        if ( ( srb->syncRequest == kSCSIParallelFeature_AttemptNegotiation ) &&
             ( chipId == kChipIdSym875 ) )
        {
            nexus->msgData[msgIndex++] = 50000 / 4000;
            nexus->msgData[msgIndex++] = 16;
        }
        else
        {
            nexus->msgData[msgIndex++] = 0;
            nexus->msgData[msgIndex++] = 0;
        }
    }

    srb->srbMsgLength = msgIndex;

    if ( ( srb->srbCDBFlags &
           ( kSym8xxCDBFlagsNegotiateWDTR | kSym8xxCDBFlagsNegotiateSDTR ) ) ==
         ( kSym8xxCDBFlagsNegotiateWDTR | kSym8xxCDBFlagsNegotiateSDTR ) )
    {
        msgIndex -= 5;
    }

    nexus->msg.length = OSSwapHostToLittleInt32 ( msgIndex );
}

bool
Sym8xxSCSIController::Sym8xxUpdateSGList ( SRB *srb )
{
    IODMACommand::Segment32 range;
    UInt64 offset;
    UInt32 bytesLeft;
    UInt32 i;
    UInt32 segmentCount;
    IOReturn status;

    if ( srb->xferCount == 0 )
        return true;

    if ( srb->dmaCommand == NULL || srb->dmaPrepared == false )
        return false;

    offset = srb->xferOffset;
    bytesLeft = srb->xferCount - srb->xferOffset;
    i = 2;

    while ( bytesLeft > 0 && i < ( MAX_SGLIST_ENTRIES - 1 ) )
    {
        segmentCount = 1;
        bzero ( &range, sizeof ( range ) );

        status = srb->dmaCommand->gen32IOVMSegments (
            &offset,
            &range,
            &segmentCount );

        if ( status != kIOReturnSuccess || segmentCount != 1 )
            return false;

        if ( range.fLength == 0 ||
             range.fLength > bytesLeft ||
             range.fLength > kSym8xxMaximumSegmentByteCount )
        {
            return false;
        }

        srb->nexus.sgListData[i].physAddr =
            OSSwapHostToLittleInt32 ( range.fIOVMAddr );
        srb->nexus.sgListData[i].length =
            OSSwapHostToLittleInt32 (
                ( UInt32 ) range.fLength | srb->directionMask );

        bytesLeft -= ( UInt32 ) range.fLength;
        i++;
    }

    if ( bytesLeft == 0 )
    {
        srb->nexus.sgListData[i].length =
            OSSwapHostToLittleInt32 ( 0x90080000 );
        srb->nexus.sgListData[i].physAddr =
            OSSwapHostToLittleInt32 ( 0x00000000 );
    }
    else
    {
        srb->nexus.sgListData[i].length =
            OSSwapHostToLittleInt32 ( 0x98080000 );
        srb->nexus.sgListData[i].physAddr =
            OSSwapHostToLittleInt32 ( A_sglist_complete );
    }

    srb->xferOffsetPrev = srb->xferOffset;
    srb->xferOffset = srb->xferCount - bytesLeft;

    return true;
}
