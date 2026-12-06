// Enhanced Sample Data for VisionDesk AI - Smart Supermarket Intelligence and Management System

export const summaryMetrics = {
  totalSales: {
    title: 'Total Sales',
    value: '$128,450.00',
    change: '+14.2%',
    isPositive: true,
    subtext: 'vs. last week ($112,480)',
    icon: 'DollarSign',
    badge: 'Real-time',
    gradient: 'from-blue-600 via-indigo-600 to-blue-800',
    shadow: 'shadow-blue-500/25',
    accentColor: '#3b82f6',
    sparkline: [45, 52, 49, 62, 58, 71, 85]
  },
  totalOrders: {
    title: 'Total Orders',
    value: '3,842',
    change: '+8.5%',
    isPositive: true,
    subtext: '340 orders placed today',
    icon: 'ShoppingCart',
    badge: 'Today',
    gradient: 'from-purple-600 via-violet-600 to-purple-800',
    shadow: 'shadow-purple-500/25',
    accentColor: '#8b5cf6',
    sparkline: [28, 35, 32, 45, 42, 55, 68]
  },
  bestSellingProduct: {
    title: 'Best-Selling Product',
    value: 'Organic Whole Milk 1L',
    change: '1,420 units sold',
    isPositive: true,
    subtext: 'Gross Revenue: $5,680.00',
    icon: 'Award',
    badge: 'Top Pick',
    gradient: 'from-teal-500 via-emerald-600 to-teal-800',
    shadow: 'shadow-teal-500/25',
    accentColor: '#14b8a6',
    sparkline: [30, 40, 38, 50, 48, 62, 75]
  },
  activeCounters: {
    title: 'Active Billing Counters',
    value: '8 / 10 Active',
    change: '80% Capacity',
    isPositive: true,
    subtext: 'Avg. wait time: 1.8 mins',
    icon: 'CreditCard',
    badge: 'Optimal Flow',
    gradient: 'from-amber-500 via-orange-600 to-rose-600',
    shadow: 'shadow-orange-500/25',
    accentColor: '#f97316',
    sparkline: [6, 7, 7, 8, 8, 9, 8]
  }
};

export const salesTrends = {
  today: [
    { label: '08:00', sales: 2400, footfall: 65, orders: 48 },
    { label: '10:00', sales: 4800, footfall: 140, orders: 96 },
    { label: '12:00', sales: 9200, footfall: 290, orders: 185 },
    { label: '14:00', sales: 7400, footfall: 210, orders: 142 },
    { label: '16:00', sales: 8600, footfall: 250, orders: 170 },
    { label: '18:00', sales: 14500, footfall: 420, orders: 288 },
    { label: '20:00', sales: 11800, footfall: 360, orders: 234 },
    { label: '22:00', sales: 5100, footfall: 120, orders: 82 }
  ],
  weekly: [
    { label: 'Mon', sales: 15400, footfall: 1200, orders: 490 },
    { label: 'Tue', sales: 16800, footfall: 1350, orders: 530 },
    { label: 'Wed', sales: 14900, footfall: 1180, orders: 475 },
    { label: 'Thu', sales: 18200, footfall: 1510, orders: 580 },
    { label: 'Fri', sales: 22600, footfall: 1980, orders: 720 },
    { label: 'Sat', sales: 31400, footfall: 2840, orders: 980 },
    { label: 'Sun', sales: 29150, footfall: 2610, orders: 890 }
  ],
  monthly: [
    { label: 'Jan', sales: 94000, footfall: 38000, orders: 12400 },
    { label: 'Feb', sales: 88000, footfall: 35000, orders: 11800 },
    { label: 'Mar', sales: 102000, footfall: 42000, orders: 13900 },
    { label: 'Apr', sales: 98000, footfall: 40500, orders: 13200 },
    { label: 'May', sales: 115000, footfall: 47000, orders: 15400 },
    { label: 'Jun', sales: 128450, footfall: 52000, orders: 17100 }
  ]
};

// Top Product Performance Data for Bar/Performance Chart
export const productPerformanceData = [
  { name: 'Organic Whole Milk', category: 'Dairy', sales: 5680, units: 1420, fill: '#3b82f6' },
  { name: 'Hass Avocados (Pack of 4)', category: 'Produce', sales: 4920, units: 984, fill: '#10b981' },
  { name: 'Artisan Sourdough', category: 'Bakery', sales: 3850, units: 770, fill: '#8b5cf6' },
  { name: 'Cold Brew Coffee 500ml', category: 'Beverages', sales: 3410, units: 682, fill: '#06b6d4' },
  { name: 'Extra Virgin Olive Oil 1L', category: 'Pantry', sales: 3120, units: 260, fill: '#f59e0b' },
  { name: 'Greek Honey Yogurt', category: 'Dairy', sales: 2790, units: 620, fill: '#ec4899' }
];

// Billing Counters with Low (green), Moderate (orange), and Crowded (red) queues
export const billingCounters = [
  {
    id: 'C-01',
    name: 'Counter 01 (Express)',
    operator: 'Sarah Jenkins',
    queueLength: 2,
    waitTime: '1.2 mins',
    status: 'low', // 'low' | 'moderate' | 'crowded'
    statusLabel: 'Low Queue',
    isRecommended: false,
    speed: '45 items/min'
  },
  {
    id: 'C-02',
    name: 'Counter 02 (Standard)',
    operator: 'David Kim',
    queueLength: 4,
    waitTime: '2.8 mins',
    status: 'moderate',
    statusLabel: 'Moderate',
    isRecommended: false,
    speed: '38 items/min'
  },
  {
    id: 'C-03',
    name: 'Counter 03 (Standard)',
    operator: 'Maria Rodriguez',
    queueLength: 5,
    waitTime: '3.6 mins',
    status: 'moderate',
    statusLabel: 'Moderate',
    isRecommended: false,
    speed: '32 items/min'
  },
  {
    id: 'C-04',
    name: 'Counter 04 (Bulk Orders)',
    operator: 'Alex Turner',
    queueLength: 8,
    waitTime: '6.4 mins',
    status: 'crowded',
    statusLabel: 'Crowded Queue',
    isRecommended: false,
    speed: '25 items/min'
  },
  {
    id: 'C-05',
    name: 'Counter 05 (Express)',
    operator: 'Priya Sharma',
    queueLength: 1,
    waitTime: '0.6 mins',
    status: 'low',
    statusLabel: 'Least Crowded',
    isRecommended: true,
    speed: '50 items/min'
  },
  {
    id: 'C-06',
    name: 'Self-Checkout Zone A',
    operator: 'Automated AI Vision',
    queueLength: 1,
    waitTime: '0.5 mins',
    status: 'low',
    statusLabel: 'Fast Track',
    isRecommended: true,
    speed: 'Instant Scan'
  },
  {
    id: 'C-07',
    name: 'Self-Checkout Zone B',
    operator: 'Automated AI Vision',
    queueLength: 3,
    waitTime: '1.8 mins',
    status: 'moderate',
    statusLabel: 'Moderate',
    isRecommended: false,
    speed: 'Instant Scan'
  },
  {
    id: 'C-08',
    name: 'Counter 08 (Standard)',
    operator: 'John Henderson',
    queueLength: 7,
    waitTime: '5.2 mins',
    status: 'crowded',
    statusLabel: 'Crowded Queue',
    isRecommended: false,
    speed: '29 items/min'
  }
];

// Top Product Categories Breakdown
export const categoryBreakdown = [
  { name: 'Fresh Produce', sales: 34200, percentage: 28, color: 'from-emerald-400 to-teal-500', barColor: 'bg-emerald-500' },
  { name: 'Dairy & Chilled', sales: 26800, percentage: 22, color: 'from-blue-400 to-cyan-500', barColor: 'bg-blue-500' },
  { name: 'Packaged Pantry', sales: 21500, percentage: 18, color: 'from-purple-400 to-violet-500', barColor: 'bg-purple-500' },
  { name: 'Beverages', sales: 18400, percentage: 15, color: 'from-amber-400 to-orange-500', barColor: 'bg-amber-500' },
  { name: 'Bakery & Deli', sales: 14200, percentage: 11, color: 'from-pink-400 to-rose-500', barColor: 'bg-pink-500' },
  { name: 'Household & Personal Care', sales: 7350, percentage: 6, color: 'from-indigo-400 to-blue-600', barColor: 'bg-indigo-500' }
];

// Recent Sales Activity
export const recentSalesActivity = [
  {
    id: 'TXN-98421',
    customer: 'Eleanor Vance',
    avatar: 'EV',
    counter: 'Counter 02',
    items: 12,
    amount: '$84.50',
    method: 'Contactless Card',
    status: 'Completed',
    statusColor: 'emerald',
    time: 'Just now'
  },
  {
    id: 'TXN-98420',
    customer: 'Marcus Chen',
    avatar: 'MC',
    counter: 'Self-Checkout A',
    items: 4,
    amount: '$22.30',
    method: 'Apple Pay',
    status: 'Completed',
    statusColor: 'emerald',
    time: '2 mins ago'
  },
  {
    id: 'TXN-98419',
    customer: 'Sophia Martinez',
    avatar: 'SM',
    counter: 'Counter 03',
    items: 28,
    amount: '$164.80',
    method: 'Credit Card',
    status: 'Completed',
    statusColor: 'emerald',
    time: '5 mins ago'
  },
  {
    id: 'TXN-98418',
    customer: 'Liam O’Connor',
    avatar: 'LO',
    counter: 'Counter 01',
    items: 6,
    amount: '$35.20',
    method: 'Cash',
    status: 'Completed',
    statusColor: 'emerald',
    time: '8 mins ago'
  },
  {
    id: 'TXN-98417',
    customer: 'Aaliyah Khan',
    avatar: 'AK',
    counter: 'Counter 05',
    items: 42,
    amount: '$312.90',
    method: 'Card / UPI',
    status: 'Processing',
    statusColor: 'amber',
    time: '12 mins ago'
  },
  {
    id: 'TXN-98416',
    customer: 'Ethan Wright',
    avatar: 'EW',
    counter: 'Self-Checkout B',
    items: 3,
    amount: '$18.45',
    method: 'Google Pay',
    status: 'Completed',
    statusColor: 'emerald',
    time: '15 mins ago'
  }
];

// Interactive Notification Cards for Queue Updates & AI Vision
export const initialNotifications = [
  {
    id: 1,
    title: 'Counter 04 Queue Crowded',
    description: 'AI Camera #3 detected 8 shoppers waiting (>6.4m wait time).',
    recommendation: 'Recommend redirecting shoppers to Counter 05 or opening Counter 09.',
    severity: 'crowded', // red
    category: 'queue',
    time: '3m ago',
    read: false
  },
  {
    id: 2,
    title: 'Optimal Flow at Counter 05',
    description: 'Cashier Priya Sharma reached 50 items/min checkout speed.',
    recommendation: 'Assigned as the recommended counter for incoming shoppers.',
    severity: 'low', // green
    category: 'queue',
    time: '8m ago',
    read: false
  },
  {
    id: 3,
    title: 'Moderate Build-up at Counter 03',
    description: 'Queue reached 5 shoppers with multiple bulk basket carts.',
    recommendation: 'Self-Checkout Zone A has zero wait time for under 10 items.',
    severity: 'moderate', // orange
    category: 'queue',
    time: '14m ago',
    read: false
  },
  {
    id: 4,
    title: 'Dairy Shelf Low Stock Detected',
    description: 'Computer Vision flagged Organic Whole Milk shelf under 15% threshold.',
    recommendation: 'Restock notification dispatched to Backroom Staff #2.',
    severity: 'info', // purple
    category: 'inventory',
    time: '21m ago',
    read: true
  }
];
