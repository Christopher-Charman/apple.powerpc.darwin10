/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * Per-task state for the Snow Leopard IOSCSIParallelInterfaceController port.
 */

#ifndef _SYM8XX_SRB_H
#define _SYM8XX_SRB_H

enum Sym8xxAdapterStatus
{
    kSym8xxAdapterStatusSuccess = 0,
    kSym8xxAdapterStatusProtocolError,
    kSym8xxAdapterStatusSelectionTimeout,
    kSym8xxAdapterStatusMsgReject,
    kSym8xxAdapterStatusParityError
};

enum
{
    kSym8xxCDBFlagsNegotiateSDTR = 0x00000001,
    kSym8xxCDBFlagsNegotiateWDTR = 0x00000002
};

typedef struct SRB SRB;

struct SRB
{
    SRB                         *srbPhys;
    SCSIParallelTaskIdentifier  parallelTask;

    UInt32                      srbCDBFlags;
    Sym8xxAdapterStatus         srbAdapterStatus;
    UInt8                       srbSCSIStatus;

    UInt8                       srbMsgResid;
    UInt8                       srbMsgLength;

    UInt8                       target;
    UInt8                       lun;
    UInt8                       tag;

    UInt8                       negotiateSDTRComplete;
    UInt8                       negotiateWDTRComplete;

    SCSIParallelFeatureRequest  syncRequest;
    SCSIParallelFeatureRequest  wideRequest;

    UInt32                      directionMask;

    IODMACommand                *dmaCommand;
    bool                        dmaPrepared;

    UInt32                      xferOffset;
    UInt32                      xferOffsetPrev;
    UInt32                      xferCount;
    UInt32                      xferDone;

    Nexus                       nexus;
};

#endif
