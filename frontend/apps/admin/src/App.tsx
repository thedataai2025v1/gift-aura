import { Route, Routes } from "react-router-dom"

import { AdminLayout } from "./components/AdminLayout"
import { RequireAdmin } from "./components/RequireAdmin"
import { useBootstrapAuth } from "./hooks/useBootstrapAuth"
import { Categories } from "./pages/Categories"
import { Coupons } from "./pages/Coupons"
import { CustomerDetail } from "./pages/CustomerDetail"
import { Customers } from "./pages/Customers"
import { Dashboard } from "./pages/Dashboard"
import { Login } from "./pages/Login"
import { OrderDetail } from "./pages/OrderDetail"
import { Orders } from "./pages/Orders"
import { ProductForm } from "./pages/ProductForm"
import { Products } from "./pages/Products"
import { Reviews } from "./pages/Reviews"

function App() {
  const isReady = useBootstrapAuth()

  if (!isReady) {
    return <div className="flex min-h-screen items-center justify-center text-sm text-text-muted">Loading…</div>
  }

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<RequireAdmin />}>
        <Route element={<AdminLayout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/products" element={<Products />} />
          <Route path="/products/:id" element={<ProductForm />} />
          <Route path="/categories" element={<Categories />} />
          <Route path="/orders" element={<Orders />} />
          <Route path="/orders/:orderNumber" element={<OrderDetail />} />
          <Route path="/coupons" element={<Coupons />} />
          <Route path="/customers" element={<Customers />} />
          <Route path="/customers/:id" element={<CustomerDetail />} />
          <Route path="/reviews" element={<Reviews />} />
        </Route>
      </Route>
    </Routes>
  )
}

export default App
