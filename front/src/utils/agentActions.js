export function escapeHtml(text) {
  const div = document.createElement('div')
  div.textContent = String(text ?? '')
  return div.innerHTML
}

export function extractConfirmAction(text) {
  const regex = /\[CONFIRM_ACTION\]([\s\S]*?)\[\/CONFIRM_ACTION\]/g
  let match
  let action = null

  while ((match = regex.exec(text)) !== null) {
    const block = match[1]
    const getField = (name) => {
      const fieldMatch = block.match(new RegExp(`${name}:\\s*(.+)`))
      return fieldMatch ? fieldMatch[1].trim() : ''
    }

    action = {
      department: getField('department'),
      title: getField('title'),
      reason: getField('reason')
    }
  }

  return action
}

export function stripConfirmActions(text) {
  return text.replace(/\[CONFIRM_ACTION\][\s\S]*?\[\/CONFIRM_ACTION\]/g, '')
}

export function detectTicketRequest(text) {
  const patterns = [
    /是否需要.*工单/,
    /需要我.*创建.*工单/,
    /需要我.*发送.*工单/,
    /是否要.*工单/,
    /是否.*创建.*工单/,
    /需要.*发送预警/,
    /需要.*通知/,
    /创建供应链.*工单/,
    /发送.*紧急工单/,
    /是否立即.*通知/
  ]

  return patterns.some((pattern) => pattern.test(text))
}

export function extractTicketInfoFromText(text) {
  if (text.includes('供应链') || text.includes('库存') || text.includes('备货')) {
    return {
      department: '供应链部',
      title: '库存紧急预警工单',
      reason: '检测到库存异常，需要紧急补货或调整策略'
    }
  }

  if (text.includes('亏损') || text.includes('利润') || text.includes('退货')) {
    return {
      department: '运营部',
      title: '抖音渠道亏损预警工单',
      reason: '检测到渠道亏损，建议暂停投放并排查原因'
    }
  }

  if (text.includes('广告') || text.includes('投流') || text.includes('ROI')) {
    return {
      department: '市场部',
      title: '广告投放效果预警工单',
      reason: '广告ROI过低，建议优化投放策略'
    }
  }

  return {
    department: '运营部',
    title: '财务异常预警工单',
    reason: '检测到异常情况，建议及时处理'
  }
}

export function resolvePendingAction(text) {
  const structuredAction = extractConfirmAction(text)
  if (structuredAction) {
    return structuredAction
  }

  if (detectTicketRequest(text)) {
    return extractTicketInfoFromText(text)
  }

  return null
}
