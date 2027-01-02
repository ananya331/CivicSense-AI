export interface Case {
  id: string
  status: string
  category: string
  description: string
  locality: string
  ward: string | null
  pin: string | null
  created_at: string
  city: string
}
export type History = {
  status: string
  created_at: string
  note: string | null
}
export type Observation = {
  id: string
  note: string
  reference: string | null
  created_at: string
  photo: boolean
}
export type Evidence = { observations: Observation[]; photo: boolean }
export const date = (v: string) =>
  new Date(v).toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    dateStyle: 'medium',
    timeStyle: 'short',
  }) + ' IST'
export function readImage(file: File | null) {
  if (!file) return null
  return new Promise<string>((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result))
    reader.onerror = () => reject(new Error('Select the photo again.'))
    reader.readAsDataURL(file)
  })
}
export function download(data: Blob, name: string) {
  const link = document.createElement('a')
  link.href = URL.createObjectURL(data)
  link.download = name
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 30000)
}
