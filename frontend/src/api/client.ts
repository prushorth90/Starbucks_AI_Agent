export type RecommendRequest = {
  location_query: string
  mood_text: string
}

export type WeatherContext = {
  location_name: string
  temp_f: number
  feels_like_f: number
  condition_text: string
  is_cold: boolean
  is_hot: boolean
  is_rainy: boolean
  is_snowy: boolean
  is_clear: boolean
}

export type Drink = {
  id: string
  name: string
  category: 'coffee' | 'tea' | 'frappuccino' | 'refresher'
  served: 'hot' | 'iced' | 'blended'
  caffeine: 'none' | 'low' | 'med' | 'high'
  sweetness: 'low' | 'med' | 'high'
  intensity: 'light' | 'med' | 'bold'
  flavor_notes: string[]
  tags: string[]
  allergens?: string[] | null
}

export type RecommendationItem = {
  drink: Drink
  score: number
  reason: string
}

export type RecommendResponse = {
  weather: WeatherContext
  recommendations: RecommendationItem[]
}

export async function postRecommend(payload: RecommendRequest): Promise<RecommendResponse> {
  const resp = await fetch('/api/recommend', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })

  if (!resp.ok) {
    const text = await resp.text()
    throw new Error(text || 'Request failed')
  }

  return resp.json()
}
