import { Route, Routes } from "react-router-dom"

import { Footer } from "./components/layout/Footer"
import { Header } from "./components/layout/Header"
import { useBootstrapAuth } from "./hooks/useBootstrapAuth"
import { Cart } from "./pages/Cart"
import { CategoryListing } from "./pages/CategoryListing"
import { Checkout } from "./pages/Checkout"
import { Home } from "./pages/Home"
import { Login } from "./pages/Login"
import { OrderConfirmation } from "./pages/OrderConfirmation"
import { OrderHistory } from "./pages/OrderHistory"
import { ProductDetail } from "./pages/ProductDetail"
import { Register } from "./pages/Register"
import { About } from "./pages/static/About"
import { Contact } from "./pages/static/Contact"
import { PrivacyPolicy } from "./pages/static/PrivacyPolicy"
import { RefundPolicy } from "./pages/static/RefundPolicy"
import { Terms } from "./pages/static/Terms"
import { Wishlist } from "./pages/Wishlist"

function App() {
  useBootstrapAuth()

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <Header />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/category/:slug" element={<CategoryListing />} />
          <Route path="/product/:slug" element={<ProductDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/order-confirmation/:orderNumber" element={<OrderConfirmation />} />
          <Route path="/account/orders" element={<OrderHistory />} />
          <Route path="/wishlist" element={<Wishlist />} />
          <Route path="/about" element={<About />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/privacy-policy" element={<PrivacyPolicy />} />
          <Route path="/refund-policy" element={<RefundPolicy />} />
          <Route path="/terms" element={<Terms />} />
        </Routes>
      </main>
      <Footer />
    </div>
  )
}

export default App
