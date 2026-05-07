import { Box, Paper, Typography } from '@mui/material'

export type ChatRole = 'user' | 'assistant'

export type ChatMessageModel = {
  role: ChatRole
  text: string
}

export default function ChatMessage({ message }: { message: ChatMessageModel }) {
  const isUser = message.role === 'user'

  return (
    <Box sx={{ display: 'flex', justifyContent: isUser ? 'flex-end' : 'flex-start', my: 1 }}>
      <Paper sx={{ px: 2, py: 1.25, maxWidth: 680 }} elevation={1}>
        <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
          {message.text}
        </Typography>
      </Paper>
    </Box>
  )
}
