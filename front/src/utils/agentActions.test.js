import { describe, expect, it } from 'vitest'
import {
  detectTicketRequest,
  extractConfirmAction,
  extractTicketInfoFromText,
  stripConfirmActions
} from './agentActions'

describe('agent action parsing', () => {
  it('extracts structured confirm action fields', () => {
    const text = `分析完成。

[CONFIRM_ACTION]
action: send_ticket
department: 运营部
title: 【紧急】抖音渠道亏损
reason: 退货率过高，需要暂停投放
[/CONFIRM_ACTION]`

    expect(extractConfirmAction(text)).toEqual({
      department: '运营部',
      title: '【紧急】抖音渠道亏损',
      reason: '退货率过高，需要暂停投放'
    })
  })

  it('removes confirm action blocks from markdown text', () => {
    const text = '结论\n[CONFIRM_ACTION]\ntitle: A\n[/CONFIRM_ACTION]\n后续'

    expect(stripConfirmActions(text)).toBe('结论\n\n后续')
  })

  it('detects natural language ticket requests and classifies stock requests', () => {
    const text = '库存即将不足，是否立即通知供应链并创建供应链紧急工单？'

    expect(detectTicketRequest(text)).toBe(true)
    expect(extractTicketInfoFromText(text)).toEqual({
      department: '供应链部',
      title: '库存紧急预警工单',
      reason: '检测到库存异常，需要紧急补货或调整策略'
    })
  })
})
