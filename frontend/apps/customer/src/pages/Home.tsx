import { IconGift, IconPackage, IconShieldCheck, IconTruck } from "@tabler/icons-react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { CategoryIcon } from "../components/common/CategoryIcon";
import { ProductCard } from "../components/product/ProductCard";
import { fetchCategories, fetchProducts } from "../lib/api";

export function Home() {
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const { data: featured } = useQuery({
    queryKey: ["products", { featured: true }],
    queryFn: () => fetchProducts({ featured: true, page_size: 4 }),
  });

  return (
    <div>
      <section className="flex flex-col items-center justify-between gap-6 bg-brand-light px-8 py-10 sm:flex-row">
        <div>
          <h1 className="text-3xl font-medium leading-tight text-brand">
            Gifts for
            <br />
            Every Moment
          </h1>
          <p className="mt-2 text-sm text-text-secondary">
            Birthday, Anniversary, Wedding,
            <br />
            Festival &amp; Personalized gifts — all in one place
          </p>
          <Link to="/category/birthday-gifts" className="mt-4 inline-block rounded-md bg-brand px-5 py-2 text-sm text-white">
            Shop now
          </Link>
        </div>
        <div className="flex h-32 w-52 flex-col items-center justify-center rounded-lg bg-brand-tint text-center text-sm text-brand">
          <IconGift className="mb-1 h-10 w-10" />
          Gift hampers &amp; more
        </div>
      </section>

      <section className="px-8 py-6">
        <h2 className="mb-3 text-base font-medium text-text-primary">Shop by category</h2>
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-6">
          {categories?.map((category) => (
            <Link key={category.id} to={`/category/${category.slug}`} className="text-center">
              <div
                className="mb-1 flex aspect-square items-center justify-center rounded-lg"
                style={{ backgroundColor: `${category.color_hex}1a`, color: category.color_hex }}
              >
                <CategoryIcon icon={category.icon} className="h-6 w-6" />
              </div>
              <div className="text-xs text-text-secondary">{category.name}</div>
            </Link>
          ))}
        </div>
      </section>

      <div className="mx-8 mb-6 flex items-center justify-between rounded-lg border border-brand-tint bg-brand-light px-5 py-3.5">
        <div>
          <div className="text-sm font-medium text-brand">First order special — 10% off!</div>
          <div className="mt-0.5 text-xs text-text-secondary">
            Use code GIFT10 at checkout. Valid on all orders above ₹499
          </div>
        </div>
        <div className="rounded-md bg-brand px-3.5 py-1.5 text-xs text-white">GIFT10</div>
      </div>

      <section className="px-8 pb-6">
        <h2 className="mb-3 text-base font-medium text-text-primary">Top gifts this week</h2>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {featured?.items.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>

      <section className="grid grid-cols-2 gap-2 px-8 pb-8 sm:grid-cols-4">
        <TrustItem icon={IconTruck} title="Free shipping" subtitle="On orders above ₹999" />
        <TrustItem icon={IconShieldCheck} title="100% genuine" subtitle="Quality guaranteed" />
        <TrustItem icon={IconPackage} title="Easy returns" subtitle="7 day return policy" />
        <TrustItem icon={IconGift} title="Gift wrapping" subtitle="Free on every order" />
      </section>
    </div>
  );
}

function TrustItem({
  icon: Icon,
  title,
  subtitle,
}: {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  subtitle: string;
}) {
  return (
    <div className="rounded-lg bg-surface-1 p-3 text-center">
      <Icon className="mx-auto mb-1 h-5 w-5 text-brand" />
      <div className="text-sm font-medium text-text-primary">{title}</div>
      <div className="text-xs text-text-muted">{subtitle}</div>
    </div>
  );
}
