"use client"

import { useEffect, useState } from "react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { AlertTriangle, ShoppingCart, Zap } from "lucide-react"

interface Product {
  id: number
  name: string
  description: string
  price: number
  curse_level: number
  category: string
  image_prompt: string
}

export default function Home() {
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [simulating, setSimulating] = useState(false)

  useEffect(() => {
    fetch("http://localhost:8000/products")
      .then((res) => res.json())
      .then((data) => {
        setProducts(data)
        setLoading(false)
      })
      .catch((err) => {
        console.error("Failed to fetch products", err)
        setLoading(false)
      })
  }, [])

  const startBlackFriday = async () => {
    setSimulating(true)
    try {
      await fetch("http://localhost:8000/simulation/black-friday?intensity=20&error_rate=0.05", {
        method: "POST",
      })
      alert("Black Friday Chaos Started! Check your Observability Dashboard.")
    } catch (e) {
      alert("Failed to start simulation")
    }
    setTimeout(() => setSimulating(false), 2000)
  }

  const buyProduct = async (productId: number, productName: string) => {
    try {
      const res = await fetch(`http://localhost:8000/buy?product_id=${productId}`, {
        method: "POST",
      })
      
      if (!res.ok) throw new Error("Transaction failed")
      
      const data = await res.json()
      alert(`✅ SOLD! \n\nYou bought: ${productName}\nCurse Applied: ${data.curse_applied ? "YES (Good luck!)" : "No"}`)
    } catch (e) {
      alert("❌ Purchase failed. The card declined (or the item rejected you).")
    }
  }

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 font-sans p-8">
      <header className="mb-12 text-center">
        <h1 className="text-4xl font-extrabold tracking-tight lg:text-5xl mb-4 text-yellow-500">
          Needful Things
        </h1>
        <p className="text-xl text-neutral-400">
          Curated items for the discerning soul. Prices you can't refuse.
        </p>
      </header>

      <main className="container mx-auto">
        {loading ? (
          <div className="text-center">Loading cursed items...</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {products.map((product) => (
              <Card key={product.id} className="bg-neutral-900 border-neutral-800 text-neutral-100 overflow-hidden flex flex-col">
                <div className="relative h-48 bg-neutral-800 w-full object-cover">
                  {/* 
                     TODO: NANO BANANA GENERATED IMAGES GO HERE 
                     Replace the src below with the generated image URL based on product.image_prompt 
                  */}
                  <img 
                    src={`/images/${product.id}.png?v=${new Date().getTime()}`} 
                    alt={product.name}
                    className="w-full h-full object-cover opacity-80 hover:opacity-100 transition-opacity"
                  />
                  <div className="absolute top-2 right-2">
                    <Badge className="bg-black/90 text-yellow-400 border-yellow-500/50 shadow-md backdrop-blur-sm">
                      {product.category}
                    </Badge>
                  </div>
                </div>
                
                <CardHeader>
                  <CardTitle className="text-xl">{product.name}</CardTitle>
                  <CardDescription className="text-neutral-400 mt-2">
                    {product.description}
                  </CardDescription>
                </CardHeader>
                
                <CardContent className="flex-grow">
                  <div className="flex items-baseline justify-between mt-2">
                    <span className="text-2xl font-bold">R$ {product.price.toFixed(2)}</span>
                  </div>
                  <div className="mt-4 p-3 bg-red-950/30 border border-red-900/50 rounded-md flex items-start gap-2 text-sm text-red-400">
                    <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0" />
                    <span>
                      <strong className="block text-red-300">Curse Level: {product.curse_level}/10</strong>
                      Warning: Side effects are legally binding.
                    </span>
                  </div>
                </CardContent>

                <CardFooter>
                  <Button 
                    className="w-full bg-yellow-600 hover:bg-yellow-700 text-black font-bold"
                    onClick={() => buyProduct(product.id, product.name)}
                  >
                    <ShoppingCart className="w-4 h-4 mr-2" /> Buy Now
                  </Button>
                </CardFooter>
              </Card>
            ))}
          </div>
        )}
      </main>

      <footer className="mt-20 border-t border-neutral-800 pt-8 text-center">
        <p className="text-neutral-500 mb-4">
          &copy; 2025 Lucius Needful. All souls reserved.
        </p>
        <Button 
          onClick={startBlackFriday} 
          disabled={simulating}
          className="bg-red-900 hover:bg-red-800 text-red-100 border border-red-700"
        >
          <Zap className="w-4 h-4 mr-2" />
          {simulating ? "Unleashing Chaos..." : "Simulate Black Friday (Load Test)"}
        </Button>
      </footer>
    </div>
  )
}