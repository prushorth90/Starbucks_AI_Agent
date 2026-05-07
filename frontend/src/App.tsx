import { useMemo, useState } from 'react'
import {
  Box,
  Button,
  Container,
  Divider,
  Paper,
  Stack,
  TextField,
  Typography
} from '@mui/material'
import ChatMessage, { ChatMessageModel } from './components/ChatMessage'
import { postRecommend } from './api/client'

function weatherSummary(w: { location_name: string; temp_f: number; feels_like_f: number; condition_text: string }) {
  const t = Math.round(w.temp_f)
  const f = Math.round(w.feels_like_f)
  return `Weather in ${w.location_name}: ${t}°F (feels like ${f}°F), ${w.condition_text}.`
}

export default function App() {
  const [locationQuery, setLocationQuery] = useState('')
  const [moodText, setMoodText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [messages, setMessages] = useState<ChatMessageModel[]>(() => [
    {
      role: 'assistant',
      text: 'Tell me your city/ZIP and how you feel, and I’ll recommend a Starbucks drink based on the weather + your vibe.'
    }
  ])

  const canSend = useMemo(() => {
    return locationQuery.trim().length > 0 && moodText.trim().length > 0 && !busy
  }, [locationQuery, moodText, busy])

  async function onSend() {
    if (!canSend) return

    const userText = `Location: ${locationQuery}\nMood: ${moodText}`
    setMessages((prev) => [...prev, { role: 'user', text: userText }])
    setBusy(true)
    setError(null)

    try {
      const res = await postRecommend({ location_query: locationQuery, mood_text: moodText })
      const lines: string[] = []
      lines.push(weatherSummary(res.weather))
      lines.push('')
      res.recommendations.forEach((r, idx) => {
        lines.push(`${idx + 1}) ${r.drink.name}`)
        lines.push(`   ${r.reason}`)
      })

      setMessages((prev) => [...prev, { role: 'assistant', text: lines.join('\n') }])
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Request failed'
      setError(msg)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: 'I hit an error calling the backend. Double-check the backend is running and your OpenWeather API key is set.'
        }
      ])
    } finally {
      setBusy(false)
      setMoodText('')
    }
  }

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default', py: 4 }}>
      <Container maxWidth="md">
        <Stack spacing={2}>
          <Box>
            <Typography variant="h5" fontWeight={700}>
              Vibe & Weather Drink Curator
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Lightweight Starbucks recommendations from your mood + current weather.
            </Typography>
          </Box>

          <Paper variant="outlined" sx={{ p: 2 }}>
            <Stack spacing={2}>
              <Stack spacing={1}>
                {messages.map((m, i) => (
                  <ChatMessage key={i} message={m} />
                ))}
              </Stack>

              <Divider />

              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5}>
                <TextField
                  fullWidth
                  label="City or ZIP"
                  value={locationQuery}
                  onChange={(e) => setLocationQuery(e.target.value)}
                />
                <TextField
                  fullWidth
                  label="How are you feeling?"
                  value={moodText}
                  onChange={(e) => setMoodText(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
                      onSend()
                    }
                  }}
                />
                <Button variant="contained" onClick={onSend} disabled={!canSend}>
                  {busy ? 'Sending…' : 'Send'}
                </Button>
              </Stack>

              {error ? (
                <Typography variant="caption" color="error">
                  {error}
                </Typography>
              ) : (
                <Typography variant="caption" color="text.secondary">
                  Tip: press Ctrl/⌘ + Enter to send.
                </Typography>
              )}
            </Stack>
          </Paper>
        </Stack>
      </Container>
    </Box>
  )
}
