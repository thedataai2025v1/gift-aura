import { Link } from "react-router-dom";

const SHOP_LINKS = [
  { label: "Birthday gifts", to: "/category/birthday-gifts" },
  { label: "Anniversary gifts", to: "/category/anniversary-gifts" },
  { label: "Wedding gifts", to: "/category/wedding-gifts" },
  { label: "Festival gifts", to: "/category/festival-gifts" },
  { label: "Corporate gifts", to: "/category/corporate-gifts" },
];

const SUPPORT_LINKS = [
  { label: "Track order", to: "/account/orders" },
  { label: "Contact us", to: "/contact" },
];

const COMPANY_LINKS = [
  { label: "About us", to: "/about" },
  { label: "Privacy policy", to: "/privacy-policy" },
  { label: "Refund policy", to: "/refund-policy" },
  { label: "Terms & conditions", to: "/terms" },
];

export function Footer() {
  return (
    <footer>
      <div className="grid grid-cols-1 gap-6 bg-[#1a1a2e] px-8 py-8 text-[#aaa] sm:grid-cols-4">
        <div>
          <div className="mb-1 text-base font-medium text-white">GiftAura</div>
          <div className="mb-2 text-xs text-[#888]">Gifts for Every Moment</div>
          <div className="text-xs text-[#666]">
            Nellore, Andhra Pradesh, India
            <br />
            +91 98765 43210
            <br />
            hello@giftaura.in
          </div>
        </div>
        <FooterColumn title="Shop" links={SHOP_LINKS} />
        <FooterColumn title="Customer support" links={SUPPORT_LINKS} />
        <FooterColumn title="Company" links={COMPANY_LINKS} />
      </div>
      <div className="bg-black px-5 py-2 text-center text-[11px] text-[#666]">
        © 2026 GiftAura. All rights reserved.
      </div>
    </footer>
  );
}

function FooterColumn({ title, links }: { title: string; links: { label: string; to: string }[] }) {
  return (
    <div>
      <h4 className="mb-2 text-xs font-medium text-white">{title}</h4>
      <ul>
        {links.map((link) => (
          <li key={link.label} className="py-0.5 text-xs text-[#888]">
            <Link to={link.to} className="hover:text-white">
              {link.label}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
