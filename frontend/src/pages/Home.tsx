// src/pages/Home.tsx

import React from "react";
import { Link } from "react-router-dom";
import {
  BarChart3,
  Briefcase,
  DollarSign,
  Headphones,
  ArrowRight,
  Mail,
  Zap,
  Shield,
} from "lucide-react";

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  link: string;
}

const FeatureCard: React.FC<FeatureCardProps> = ({
  icon,
  title,
  description,
  link,
}) => {
  return (
    <Link
      to={link}
      className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md hover:border-blue-300 transition-all duration-200 group"
    >
      <div className="flex items-start space-x-4">
        <div className="flex-shrink-0 w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center text-blue-600 group-hover:bg-blue-600 group-hover:text-white transition-colors">
          {icon}
        </div>
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 mb-2 group-hover:text-blue-600 transition-colors">
            {title}
          </h3>
          <p className="text-gray-600 text-sm leading-relaxed">{description}</p>
          <div className="mt-3 flex items-center text-blue-600 text-sm font-medium">
            <span>Explore</span>
            <ArrowRight
              size={16}
              className="ml-1 group-hover:translate-x-1 transition-transform"
            />
          </div>
        </div>
      </div>
    </Link>
  );
};

export const Home: React.FC = () => {
  const features: FeatureCardProps[] = [
    {
      icon: <BarChart3 size={24} />,
      title: "Analytics Overview",
      description:
        "Monitor email processing metrics, turnaround times, and system performance with real-time dashboards and visualizations.",
      link: "/analytics",
    },
    {
      icon: <Briefcase size={24} />,
      title: "Business Insights",
      description:
        "Track business-critical communications, identify trends, and gain actionable insights from your email intelligence data.",
      link: "/business",
    },
    {
      icon: <DollarSign size={24} />,
      title: "Financial Monitoring",
      description:
        "Analyze financial communications, transaction alerts, and payment-related correspondence with intelligent categorization.",
      link: "/finance",
    },
    {
      icon: <Headphones size={24} />,
      title: "Service Operations",
      description:
        "Optimize customer service workflows, track support ticket patterns, and improve response times across all channels.",
      link: "/service",
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
      {/* Hero Section */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="text-center max-w-3xl mx-auto">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Email Intelligence Platform
            </h1>
            <p className="text-xl text-gray-600 leading-relaxed">
              Transform your email operations with AI-powered analytics,
              intelligent classification, and automated prioritization for
              enterprise-scale communication management.
            </p>
          </div>

          {/* Key Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-6 text-center border border-blue-200">
              <Mail size={32} className="mx-auto text-blue-600 mb-3" />
              <div className="text-3xl font-bold text-gray-900 mb-1">
                Real-Time
              </div>
              <div className="text-sm text-gray-600">Email Processing</div>
            </div>
            <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-6 text-center border border-green-200">
              <Zap size={32} className="mx-auto text-green-600 mb-3" />
              <div className="text-3xl font-bold text-gray-900 mb-1">
                AI-Powered
              </div>
              <div className="text-sm text-gray-600">Classification</div>
            </div>
            <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-6 text-center border border-purple-200">
              <Shield size={32} className="mx-auto text-purple-600 mb-3" />
              <div className="text-3xl font-bold text-gray-900 mb-1">
                Enterprise
              </div>
              <div className="text-sm text-gray-600">Security</div>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="max-w-7xl mx-auto px-6 py-12">
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Platform Capabilities
          </h2>
          <p className="text-gray-600">
            Explore our comprehensive suite of email intelligence tools designed
            for modern enterprises.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {features.map((feature, index) => (
            <FeatureCard key={index} {...feature} />
          ))}
        </div>
      </div>

      {/* CTA Section */}
      <div className="max-w-7xl mx-auto px-6 pb-12">
        <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg p-8 text-center text-white">
          <h3 className="text-2xl font-bold mb-3">
            Ready to Transform Your Email Operations?
          </h3>
          <p className="text-blue-100 mb-6 max-w-2xl mx-auto">
            Get started with our analytics dashboard to see real-time insights
            into your email processing pipeline.
          </p>
          <Link
            to="/analytics"
            className="inline-flex items-center px-6 py-3 bg-white text-blue-600 rounded-lg font-semibold hover:bg-blue-50 transition-colors"
          >
            View Analytics Dashboard
            <ArrowRight size={20} className="ml-2" />
          </Link>
        </div>
      </div>
    </div>
  );
};
